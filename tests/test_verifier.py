"""Positive, corruption, and overlapping-family checks for the exact verifier."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from verify_certificate import InvalidCertificate, verify, root_enclosure


def toy():
    return {'n': 5, 'base_dimension': 1,
            'bases': {'b': [[0], [1], [2], [], [0, 2]]},
            'tables': {'t': [[[0, 0], [1, 2], [3, 4]]]},
            'nodes': [{'name': 'r', 'table': 't', 'children': ['b', 'b']}],
            'root': 'r', 'dimension': 2, 'M': '2'}


class VerifierTests(unittest.TestCase):
    def test_physical_model_with_empty_rectangle(self):
        self.assertEqual(verify(toy())['M'], '2')

    def test_confusable_rectangles_rejected(self):
        c = toy(); c['tables']['t'] = [[[0, 0], [1, 1]]]
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_overlapping_rectangles_rejected(self):
        c = toy(); c['tables']['t'] = [[[0, 0], [4, 0]]]; c['M'] = '3'
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_duplicate_rectangle_rejected(self):
        c = toy(); c['tables']['t'][0].append([0, 0])
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_duplicate_base_word_rejected(self):
        c = toy(); c['bases']['b'][0].append(0)
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_invalid_word_rejected(self):
        c = toy(); c['bases']['b'][0][0] = 5
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_wrong_count_and_dimension_rejected(self):
        for key, value in [('M', '3'), ('dimension', 3)]:
            c = toy(); c[key] = value
            with self.assertRaises(InvalidCertificate): verify(c)

    def test_wrong_arity_rejected(self):
        c = toy(); c['tables']['t'][0][0] = [0]
        with self.assertRaises(InvalidCertificate): verify(c)

    def test_exact_roots(self):
        self.assertEqual(root_enclosure(25, 2, 11, 2),
                         {'lower': '5.00', 'upper': '5.01',
                          'lower_is_strict': False, 'decimal_places': 2})
        self.assertEqual(root_enclosure(5, 2, 5, 3)['lower'], '2.236')

    def test_latest_baseline_and_extension(self):
        patch = json.loads((ROOT/'data/c11_patch.json').read_text())
        baseline = json.loads((ROOT/'literature/sparks_c11_certificate.json').read_text())
        candidate = json.loads((ROOT/'theory/sparks_internal_candidate.json').read_text())
        b, c = verify(baseline), verify(candidate)
        self.assertEqual(c['M'], patch['candidate_M'])
        self.assertEqual(c['dimension'], 213)
        self.assertGreater(int(c['M']), int(b['M']))
        q, scale = int(patch['strict_lower_numerator']), int(patch['strict_lower_denominator'])
        self.assertLess(int(b['M'])*scale**213, q**213)
        self.assertLess(q**213, int(c['M'])*scale**213)

    def test_historical_baseline_and_extension(self):
        baseline = json.loads((ROOT/'theory/c11_baseline.json').read_text())
        candidate = json.loads((ROOT/'theory/c11_dynamic_candidate.json').read_text())
        b, c = verify(baseline), verify(candidate)
        self.assertEqual(b['dimension'], c['dimension'])
        self.assertGreater(int(c['M']), int(b['M']))
        # The supplied global separation matrix is not a trusted premise.
        candidate['sep'] = [[False] * len(candidate['sep']) for _ in candidate['sep']]
        self.assertEqual(verify(candidate)['M'], c['M'])


if __name__ == '__main__': unittest.main()
