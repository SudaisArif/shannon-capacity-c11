"""Exact one- and two-rectangle exchange search on a frozen C11 terminal.

Search uses node-specific separation from the exploratory implementation.
Any output must pass verify_certificate.py, which imports no search code.
"""
import argparse
import copy
import json
import sys
import time
from itertools import product, combinations
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'theory'))
from dynamic_separation import analyze, conflicts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=120)
    parser.add_argument('--input', type=Path, default=ROOT/'literature/sparks_c11_certificate.json')
    args = parser.parse_args()
    args.input = args.input.resolve()
    start = time.monotonic()
    cert = json.loads(args.input.read_text())
    auxiliary = copy.deepcopy(cert)
    auxiliary['sep'] = [[False]*len(cert['sep']) for _ in cert['sep']]
    weights, relations, _, _ = analyze(auxiliary)
    node = cert['nodes'][-1]
    children = node['children']
    rows = [tuple(x) for x in cert['tables'][node['table']][0]]
    ws = [weights[x] for x in children]
    rels = [relations[x] for x in children]
    old_weights = [prod(w[a] for w,a in zip(ws,x)) for x in rows]
    inv = [[0]*len(w) for w in ws]
    for j,x in enumerate(rows):
        for i,label in enumerate(x):
            for a in range(len(ws[i])):
                if not rels[i][a][label]: inv[i][a] |= 1<<j
    supports = [[i for i,w in enumerate(s) if w] for s in ws]
    seen = set(rows)
    candidates = []
    total = 0
    best = (0, (), 0)
    costs = {}
    def cost(mask):
        if mask not in costs:
            total = 0; m = mask
            while m:
                bit = m & -m; total += old_weights[bit.bit_length()-1]; m -= bit
            costs[mask] = total
        return costs[mask]
    for x in product(*supports):
        total += 1
        if x in seen: continue
        mask = inv[0][x[0]]
        for i in range(1,len(x)): mask &= inv[i][x[i]]
        value = prod(w[a] for w,a in zip(ws,x))
        gain = value - cost(mask)
        if gain > best[0]: best = gain, (x,), mask
        if mask.bit_count() <= 3: candidates.append((value,x,mask))
    print('Cartesian support', [len(x) for x in supports], 'total',total,
          'candidates with <=3 blockers',len(candidates),flush=True)
    pairs = 0; timed_out = False
    for i,(v,x,m) in enumerate(candidates):
        if time.monotonic()-start > args.seconds:
            timed_out = True; break
        for w,y,n in candidates[i+1:]:
            pairs += 1
            union = m | n
            gain = v+w-cost(union)
            if gain > best[0] and not conflicts(x,y,rels): best = gain,(x,y),union
    gain, additions, removed = best
    result = {'baseline':str(args.input.relative_to(ROOT)), 'baseline_M':cert['M'],
              'support_sizes':[len(x) for x in supports], 'all_supported_tuples':total,
              'candidate_pool_at_most_three_blockers':len(candidates),
              'candidate_pairs_examined':pairs,'pair_scan_complete':not timed_out,
              'elapsed_seconds':time.monotonic()-start, 'gain':str(gain),
              'new_M':str(int(cert['M'])+gain), 'added':[list(x) for x in additions],
              'removed':[j for j in range(len(rows)) if removed>>j&1],
              'scope':'Every one-rectangle replacement; two additions restricted to <=3 blockers each.'}
    (ROOT/f'results/terminal_exchange_{args.input.stem}.json').write_text(json.dumps(result,indent=2)+'\n')
    if gain:
        out = copy.deepcopy(cert)
        out['tables'][node['table']][0] = [list(x) for j,x in enumerate(rows) if not removed>>j&1]+[list(x) for x in additions]
        out['M'] = str(int(cert['M'])+gain)
        (ROOT/'results/terminal_exchange_candidate.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__': main()
