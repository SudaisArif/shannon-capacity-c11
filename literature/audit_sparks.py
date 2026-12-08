"""Independently replay a Sparks-based candidate and certify its root interval.

Usage: python3 literature/audit_sparks.py BASELINE.json CANDIDATE.json
The physical-word/occurrence-bitset checker is audit_c11.replay, which imports
no construction search code and does not trust the stored separation table.
"""
import argparse
import hashlib
import json
from pathlib import Path

from audit_c11 import replay

UPSTREAM_SHA256 = 'fd5f79d1a7091ed75ffa046fbf13871e4f02d880528bc4ad7e0c2867490e1f05'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    baseline_bytes = args.baseline.read_bytes()
    candidate_bytes = args.candidate.read_bytes()
    assert hashlib.sha256(baseline_bytes).hexdigest() == UPSTREAM_SHA256
    base = json.loads(baseline_bytes)
    candidate = json.loads(candidate_bytes)
    b, bc = replay(base)
    c, cc = replay(candidate)
    assert b == int(base['M']) and c == int(candidate['M']) and c > b
    scale = 10**30
    lo, hi = 5*scale, 6*scale
    target = c * scale**213
    while hi-lo > 1:
        mid = (lo+hi)//2
        if mid**213 < target:
            lo = mid
        else:
            hi = mid
    assert lo**213 < target < hi**213
    assert b * scale**213 < lo**213
    changes = []
    assert set(base['tables']) == set(candidate['tables'])
    for table, rows in candidate['tables'].items():
        original = base['tables'][table]
        assert len(original) == len(rows)
        for row_id, row in enumerate(rows):
            before, after = set(map(tuple, original[row_id])), set(map(tuple, row))
            if before != after:
                changes.append({'table': table, 'row': row_id,
                                'removed': sorted(before-after),
                                'added': sorted(after-before)})
    report = {
        'status': 'PASS: independent exact symbolic replay',
        'scope': 'Computational verification; external review and publication novelty are separate questions.',
        'baseline_M': str(b), 'new_M': str(c), 'gain_M': str(c-b),
        'dimension': 213,
        'baseline_sha256': UPSTREAM_SHA256,
        'candidate_sha256': hashlib.sha256(candidate_bytes).hexdigest(),
        'strict_root_lower_numerator': str(lo),
        'strict_root_upper_numerator': str(hi),
        'root_denominator': str(scale),
        'baseline_counts': bc, 'candidate_counts': cc, 'table_changes': changes,
    }
    rendered = json.dumps(report, indent=2)+'\n'
    if args.output:
        args.output.write_text(rendered)
    print(rendered, end='')


if __name__ == '__main__':
    main()
