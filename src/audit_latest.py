"""Run the separately written occurrence-bitset audit on the final C11 files."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'literature'))
from audit_c11 import replay


def main():
    patch = json.loads((ROOT/'data/c11_patch.json').read_text())
    results = []
    for file, expected in [('literature/sparks_c11_certificate.json',patch['baseline_M']),
                           ('theory/sparks_internal_candidate.json',patch['candidate_M'])]:
        raw = (ROOT/file).read_bytes()
        count, checks = replay(json.loads(raw))
        if str(count) != expected:
            raise ValueError('Independent cardinality mismatch')
        results.append({'file':file, 'M':str(count), 'checks':checks,
                        'sha256':hashlib.sha256(raw).hexdigest()})
    numerator = int(patch['strict_lower_numerator'])
    denominator = int(patch['strict_lower_denominator'])
    old, new = map(lambda x:int(x['M']),results)
    d = patch['dimension']
    if not old*denominator**d < numerator**d < new*denominator**d < (numerator+1)**d:
        raise ValueError('Exact strict comparison/root enclosure failed')
    report = {'status':'PASS', 'verification':'separate occurrence-bitset replay',
              'results':results, 'strict_comparison_and_enclosure':True}
    (ROOT/'results/latest_occurrence_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: baseline, candidate, exact comparison and strict 30-place enclosure.')


if __name__ == '__main__': main()
