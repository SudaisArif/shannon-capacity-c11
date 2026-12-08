"""Independent exact replay of node-specific C11 rectangle separation.

Uses flattened occurrence bitsets to calculate all existential conflicts,
rather than the search program's pairwise rectangle loops. It imports no
search code and does not trust the stored separation table.
"""
import copy
import json
from pathlib import Path
from math import prod

ROOT = Path(__file__).resolve().parents[1]


def replay(data):
    n, d = data['n'], data['base_dimension']
    assert n == 11 and d == 3
    alphabet = len(data['sep'])
    mass, width, conflict = {}, {}, {}
    total_rectangles = 0
    total_separation_entries = 0
    base_point_pairs = 0
    for name, groups in data['bases'].items():
        assert len(groups) == alphabet
        coords = {}
        for group in groups:
            assert len(group) == len(set(group))
            for value in group:
                assert type(value) is int and 0 <= value < n**d
                coords[value] = tuple((value // n**j) % n for j in range(d))
            for p, x in enumerate(group):
                for y in group[p+1:]:
                    base_point_pairs += 1
                    assert any((a-b) % n not in (0,1,n-1)
                               for a,b in zip(coords[x],coords[y]))
        mass[name] = [len(g) for g in groups]
        width[name] = d
        conflict[name] = []
        for first in groups:
            rowmask = 0
            for j, second in enumerate(groups):
                if any(all((a-b) % n in (0,1,n-1)
                           for a,b in zip(coords[x],coords[y]))
                       for x in first for y in second):
                    rowmask |= 1 << j
            conflict[name].append(rowmask)
    for node in data['nodes']:
        name, children = node['name'], node['children']
        assert name not in mass and all(c in mass for c in children)
        families = data['tables'][node['table']]
        rectangles, owners, family_masks = [], [], [0]*len(families)
        family_mass = [0]*len(families)
        for owner, family in enumerate(families):
            assert len({tuple(x) for x in family}) == len(family)
            for box in family:
                assert len(box) == len(children)
                assert all(type(a) is int and 0 <= a < len(mass[c])
                           for c,a in zip(children,box))
                size = prod(mass[c][a] for c,a in zip(children,box))
                if not size:
                    continue
                family_masks[owner] |= 1 << len(rectangles)
                family_mass[owner] += size
                rectangles.append(tuple(box)); owners.append(owner)
        # Column-label index of every supported rectangle occurrence.
        col_index = [[0]*len(mass[c]) for c in children]
        for i, box in enumerate(rectangles):
            for col,a in enumerate(box):
                col_index[col][a] |= 1 << i
        # For a fixed child-family, all rectangles that can conflict there.
        column_hits = []
        for col,c in enumerate(children):
            masks=[]
            for relation in conflict[c]:
                hits = 0
                for a in range(len(mass[c])):
                    if (relation >> a) & 1:
                        hits |= col_index[col][a]
                masks.append(hits)
            column_hits.append(masks)
        family_hits = [0]*len(families)
        for i,box in enumerate(rectangles):
            hits = (1 << len(rectangles))-1
            for col,a in enumerate(box):
                hits &= column_hits[col][a]
            # Self-conflict exists; every other box in this union is separate.
            assert hits & family_masks[owners[i]] == 1 << i, (name,owners[i],box)
            for other,mask in enumerate(family_masks):
                if hits & mask:
                    family_hits[owners[i]] |= 1 << other
        # Symmetry is an additional check; it is not assumed by the replay.
        for i,r in enumerate(family_hits):
            for j,s in enumerate(family_hits):
                assert ((r >> j)&1) == ((s >> i)&1)
        mass[name] = family_mass
        width[name] = sum(width[c] for c in children)
        conflict[name] = family_hits
        total_rectangles += len(rectangles)
        total_separation_entries += len(families)**2
    assert width[data['root']] == data['dimension'] == 213
    return mass[data['root']][0], {
        'base_independence_pairs': base_point_pairs,
        'supported_rectangle_occurrences': total_rectangles,
        'node_conflict_entries': total_separation_entries,
        'dimension': width[data['root']],
    }


def main():
    base = json.loads((ROOT/'theory/c11_baseline.json').read_text())
    proposal = json.loads((ROOT/'theory/dynamic_separation_result.json').read_text())
    baseline_M, counts = replay(base)
    assert baseline_M == int(base['M']) == int(proposal['baseline_M'])
    candidate = copy.deepcopy(base)
    terminal = next(n for n in candidate['nodes'] if n['name']==candidate['root'])
    candidate['tables'][terminal['table']][0] += [x['tuple'] for x in proposal['accepted']]
    new_M, new_counts = replay(candidate)
    assert new_M == int(proposal['new_M']) and new_M > baseline_M
    # Integer-only enclosure to 24 places: no approximate roots used here.
    scale = 10**24
    lo,hi = 5*scale,6*scale
    target = new_M * scale**213
    while hi-lo > 1:
        mid=(lo+hi)//2
        if mid**213 < target: lo=mid
        else: hi=mid
    assert lo**213 < target < hi**213
    # The old construction is strictly below the new lower decimal endpoint.
    assert baseline_M * scale**213 < lo**213
    report = {
        'status':'PASS: independent exact symbolic replay',
        'scope':'Computational verification, not a Lean formalization or external human review',
        'baseline_M': str(baseline_M), 'new_M': str(new_M),
        'gain_M': str(new_M-baseline_M), 'dimension':213,
        'added_terminal_tuples':[x['tuple'] for x in proposal['accepted']],
        'strict_root_lower_numerator':str(lo),
        'strict_root_upper_numerator':str(hi),
        'root_denominator':str(scale),
        'baseline_counts':counts,'candidate_counts':new_counts,
        'inductive_justification': 'Each base family is independent. Each node family is a disjoint union of Cartesian products of child families: distinct boxes have a separated coordinate. A closed-conflict matrix is recalculated exactly for every node, including equality, so family overlaps cannot cause an undetected double count.'
    }
    (ROOT/'literature/c11_independent_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
