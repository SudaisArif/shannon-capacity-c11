"""Reproduce finite checks used in the exposition; no claim of a new bound.

Run with Python 3: python3 expopaper/verification/verify.py
The pairwise code checks use exact integer arithmetic. Geometric checks
are numerical consistency checks; the paper contains their exact proofs.
"""
from itertools import combinations, product
from math import cos, pi, sqrt
from pathlib import Path
import json


def check_code(words, n, length):
    if not words or len(set(words)) != len(words):
        raise ValueError("Code is empty or contains duplicate words")
    for word in words:
        if len(word) != length or any(not 0 <= x < n for x in word):
            raise ValueError(f"Invalid word: {word}")
    pairs = 0
    for a, b in combinations(words, 2):
        if all((x-y) % n in (0, 1, n-1) for x, y in zip(a, b)):
            raise ValueError(f"Confusable words: {a}, {b}")
        pairs += 1
    return {"cycle": n, "length": length, "size": len(words),
            "pairs_checked": pairs, "confusable_pairs": 0}


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def main():
    here = Path(__file__).resolve().parent
    text = (here / "polak_schrijver_c7.txt").read_text()
    tokens = " ".join(line for line in text.splitlines()
                      if not line.startswith("#")).split()
    words = [tuple(map(int, token)) for token in tokens]
    if len(words) != 367:
        raise ValueError(f"Expected 367 codewords, received {len(words)}")
    c5 = [(i, 2*i % 5) for i in range(5)]
    report = {"c5_code": check_code(c5, 5, 2),
              "published_c7_code": check_code(words, 7, 5)}
    repeated = [a+b for a, b in product(c5, repeat=2)]
    report["c5_repeated_code"] = check_code(repeated, 5, 4)

    # Check the auxiliary cyclic construction by every nonzero difference.
    multipliers = [pow(7, j, 382) for j in range(5)]
    min_distance = min(max(min((t*q) % 382, 382-(t*q) % 382)
                           for q in multipliers) for t in range(1, 382))
    if min_distance < 108:
        raise ValueError("Auxiliary circular-graph construction failed")
    report["auxiliary_circular_code"] = {
        "modulus": 382, "length": 5, "nonzero_differences_checked": 381,
        "minimum_max_coordinate_cyclic_distance": min_distance}

    r = sqrt(1 - 1/sqrt(5))
    h = 5**(-.25)
    vectors = [(r*cos(2*pi*j/5), r*cos(2*pi*j/5-pi/2), h)
               for j in range(5)]
    norm_error = max(abs(dot(u,u)-1) for u in vectors)
    nonedge_error = max(abs(dot(vectors[i], vectors[j]))
                        for i,j in combinations(range(5),2)
                        if (i-j) % 5 in (2,3))
    if max(norm_error, nonedge_error, abs(1/h**2-sqrt(5))) > 1e-12:
        raise ValueError("Umbrella consistency check failed")
    report["umbrella_numerical_check"] = {
        "max_norm_squared_error": norm_error,
        "max_nonedge_inner_product_error": nonedge_error,
        "handle_bound": 1/h**2}
    report["numerical_values"] = {
        "sqrt5": sqrt(5), "367_fifth_root": 367**.2,
        "theta_c7": 7*cos(pi/7)/(1+cos(pi/7))}
    report["scope"] = ("Reproduction of known finite constructions and numerical "
                       "consistency checks; not a new result or an optimality proof.")
    output = json.dumps(report, indent=2)
    (here / "verification_report.json").write_text(output + "\n")
    print(output)


if __name__ == "__main__":
    main()
