"""Independent exact verifier of recursively specified odd-cycle codes.

No search-module or upstream-code imports. Only Python's standard library.
The global separation matrix in the certificate is deliberately not trusted.
Each family is a disjoint union of separated Cartesian rectangles.
All compatibility information is computed from the physical base words.
"""
import argparse
import hashlib
import json
from itertools import combinations
from math import prod
from pathlib import Path


class InvalidCertificate(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def natural(x):
    return type(x) is int and x >= 0


def physical_conflict(x, y, n, d):
    for _ in range(d):
        if (x % n - y % n) % n not in (0, 1, n - 1):
            return False
        x //= n
        y //= n
    return True


def root_enclosure(M, d, n, places=30):
    """Integer proof of q/10^places <= M^(1/d) < (q+1)/10^places."""
    scale = 10 ** places
    target = M * scale ** d
    lo, hi = 0, n * scale + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** d <= target:
            lo = mid
        else:
            hi = mid
    require(lo ** d <= target < (lo + 1) ** d, 'Root enclosure failed')
    def decimal(q):
        return f'{q // scale}.{q % scale:0{places}d}'
    return {'lower': decimal(lo), 'upper': decimal(lo + 1),
            'lower_is_strict': lo ** d < target, 'decimal_places': places}


def verify(cert):
    n, d = cert['n'], cert['base_dimension']
    require(type(n) is int and n >= 3, 'Invalid cycle size')
    require(type(d) is int and d >= 1, 'Invalid base dimension')
    # A state is (cardinalities, bitset conflict rows, dimension).
    states = {}
    checked_base_pairs = 0
    checked_rectangle_pairs = 0
    for name, families in cert['bases'].items():
        require(isinstance(families, list) and families, 'Empty base family list')
        for family in families:
            require(all(natural(x) and x < n ** d for x in family), 'Invalid physical word')
            require(len(set(family)) == len(family), 'Duplicate physical word')
            for x, y in combinations(family, 2):
                checked_base_pairs += 1
                require(not physical_conflict(x, y, n, d), 'Base family is not independent')
        conflict_rows = []
        for family in families:
            bits = 0
            for j, other in enumerate(families):
                if any(physical_conflict(x, y, n, d) for x in family for y in other):
                    bits |= 1 << j
            conflict_rows.append(bits)
        states[name] = ([len(f) for f in families], conflict_rows, d)

    node_summary = []
    for node in cert['nodes']:
        name = node['name']
        require(name not in states, 'Repeated state name')
        children = node['children']
        require(children and all(x in states for x in children), 'Non-topological DAG')
        child_states = [states[x] for x in children]
        families = cert['tables'][node['table']]
        require(isinstance(families, list) and families, 'Empty family list')
        active = []
        counts = []

        def rectangular_conflict(x, y):
            return all((state[1][a] >> b) & 1
                       for a, b, state in zip(x, y, child_states))

        for family in families:
            require(all(isinstance(t, list) and len(t) == len(children) for t in family),
                    'Wrong rectangle arity')
            for t in family:
                require(all(natural(a) and a < len(state[0])
                            for a, state in zip(t, child_states)), 'Invalid family label')
            require(len({tuple(t) for t in family}) == len(family), 'Duplicate rectangle')
            supported = [tuple(t) for t in family
                         if all(state[0][a] for a, state in zip(t, child_states))]
            for x, y in combinations(supported, 2):
                checked_rectangle_pairs += 1
                require(not rectangular_conflict(x, y), f'Conflicting rectangles at {name}')
            counts.append(sum(prod(state[0][a] for a, state in zip(t, child_states))
                              for t in supported))
            active.append(supported)

        conflict_rows = []
        for family in active:
            bits = 0
            for j, other in enumerate(active):
                if any(rectangular_conflict(x, y) for x in family for y in other):
                    bits |= 1 << j
            conflict_rows.append(bits)
        dim = sum(state[2] for state in child_states)
        states[name] = (counts, conflict_rows, dim)
        node_summary.append({'name': name, 'dimension': dim, 'sizes': [str(x) for x in counts]})

    require(cert['root'] in states, 'Missing root')
    counts, _, dimension = states[cert['root']]
    require(len(counts) == 1 and counts[0] > 0, 'Root must contain one nonempty family')
    M = counts[0]
    require(dimension == cert['dimension'], 'Incorrect declared dimension')
    require(M == int(cert['M']), 'Incorrect declared cardinality')
    return {'valid': True, 'cycle': n, 'dimension': dimension, 'M': str(M),
            'root_enclosure': root_enclosure(M, dimension, n),
            'checked_base_independence_pairs': checked_base_pairs,
            'checked_within_family_rectangle_pairs': checked_rectangle_pairs,
            'nodes': node_summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('--compare', type=Path, help='Independently verify this baseline too')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    data = args.certificate.read_bytes()
    result = verify(json.loads(data))
    result['certificate_sha256'] = hashlib.sha256(data).hexdigest()
    if args.compare:
        baseline = verify(json.loads(args.compare.read_bytes()))
        require(baseline['cycle'] == result['cycle'], 'Cannot compare different cycles')
        M, d = int(result['M']), result['dimension']
        B, e = int(baseline['M']), baseline['dimension']
        result['comparison'] = {'baseline_M': str(B), 'baseline_dimension': e,
                                'strict_improvement': M ** e > B ** d,
                                'method': 'exact integer comparison M^e > B^d'}
    encoded = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(encoded)
    print(json.dumps({k:v for k,v in result.items() if k != 'nodes'}, indent=2))


if __name__ == '__main__':
    main()
