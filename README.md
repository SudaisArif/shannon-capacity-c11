# A small certificate improvement for the Shannon capacity of C11

**Status, 8 December 2026:** an exactly checked computational refinement of
the strongest public C11 certificate located in this search. External human
review and independent novelty assessment remain outstanding. This is not
an exact capacity determination or a claim of a major breakthrough.

The new construction gives

\[
\Theta(C_{11}) > 5.295569594446965956176085820352.
\]

The pinned Sparks construction has rate
`5.295569593663310722616297328200...`. The increase is approximately
`7.83655e-10`. Both constructions have dimension **213**, so their rates can
be compared by comparing their exact integer cardinalities. No floating-point
calculation is used to establish the improvement.

## What changed

Sixteen Cartesian-product tuples were added to four internal nodes of the
Sparks construction: five at `n5`, two at `n9`, seven at `n10`, and two at `n30`.
The additions preserve every exact node separation relation. The base words,
recursion schedule, supported labels, and terminal table remain unchanged.

The general context-specific optimization approach is prior work, including
Sparks's construction. Our contribution is this particular 16-tuple extension,
its search implementation, and independently written exact verification.
See [the proof](theory/PROOF.txt), [the patch](data/c11_patch.json), and
[the research note](output/pdf/c11_research_note.pdf).

## Reproduce the result

Python 3.10 or later; the C11 checks use **only the standard library**.
Run these commands from this folder:

```sh
python3 src/build_candidate.py --fetch
python3 src/verify_certificate.py theory/sparks_internal_candidate.json \
  --compare literature/sparks_c11_certificate.json \
  --output results/latest_candidate_verification.json
python3 src/audit_latest.py
python3 -m unittest discover -s tests -v
```

The first command downloads the immutable public baseline only if absent,
checks its SHA-256, applies the recorded patch, and checks the generated
certificate hash. The verification itself runs offline. The source data and
generated full certificate are intentionally excluded from Git; this avoids
redistributing upstream artifacts without an additional licensing grant.
The patch, checksums, exact integers, and our code are included.

To repeat the search that found the extension:

```sh
python3 theory/internal_augmentation.py literature/sparks_c11_certificate.json
python3 src/build_candidate.py
```

The second command confirms that the deterministic construction agrees with
the frozen patch. Full cardinalities and final certificate hashes are in
`data/c11_patch.json`; no rounded decimal substitutes for a certificate.

## Why the verification proves a bound

The verifier starts from explicit three-coordinate words over `Z/11Z`. It
checks their independence directly and calculates every family-to-family
confusability relation, including equality. At each internal node it checks
the Cartesian rectangles are separated. This proves both independence and
disjointness, so their exact cardinalities can be summed. Induction gives an
independent set in `C11^213` without expanding its enormous list of words.

`src/verify_certificate.py` uses direct rectangle comparisons.
`literature/audit_c11.py`, called by `src/audit_latest.py`, independently uses
flattened rectangle-occurrence bitsets. Neither imports the search code.
An additional direct six-dimensional expansion is recorded in
`experimental_construction/c11_physical_audit.json`.

These are independently written **AI-assisted computational checks**, not
external human peer review or a new Lean formalization. Tests include invalid
physical words, duplicate words/rectangles, overlapping rectangles, conflicting
rectangles, wrong dimensions/counts, and exact decimal-root enclosure.

## Other experiments and limits

- An early extension of Hall's older certificate was verified, then found to
  be superseded by newer public work. It is retained as experiment history,
  not presented as a record.
- On the latest C11 terminal, all 4,608 supported label tuples were examined
  for single-rectangle replacement. A restricted two-addition scan examined
  1,608,321 pairs. Neither improved the terminal, before or after our patch.
- The C7 branch reproduced a pinned public certificate and tested additions,
  one-point swaps, and a specified class of two-point swaps. It found no
  improvement. See [its scope and reproduction commands](experimental_construction/README.txt).
- No 368-word C7 code was found or claimed. The hypothetical threshold was
  assessed, but a full search for such a code was not performed.
- A literature search cannot establish that every unpublished or unindexed
  result has been ruled out. Sources are recorded with dates and immutable
  revisions in [the source audit](literature/SOURCES.md).

## Paper integration

The revised [expository paper](paper/expository/shannon_capacity.pdf) includes a
short account of the improvement and links to this public repository:
https://github.com/SudaisArif/shannon-capacity-c11 . Its
[LaTeX source](paper/expository/shannon_capacity.tex) is included. The separate
[research note](output/pdf/c11_research_note.pdf) gives the full certificate argument.

## Attribution and AI use

Prepared for Sudais Arif with OpenAI Codex, including delegated research and
independent verification implementations. Generated code, prose and proof
explanations are incorporated. Base constructions and pre-existing tables
are credited to their original authors, including Sparks, Hall, Protti,
Buys--Polak--Zuiddam, and the classical code constructions they cite.
See `THIRD_PARTY_NOTICES.md` and the upstream notices in `literature/`.

The user-provided writing sample and the expository paper are not sources of
the new capacity claim. A GitHub repository is a reproducibility supplement;
its existence alone would not constitute peer review.
