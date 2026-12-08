# Source audit — 8 December 2026

The strongest public C11 certificate located in this search is Zach Sparks's
7 December release. Its construction rate is strictly greater than
`5.295569593663310722616297328200`. It is a public computational result, not a
claim of journal refereeing or a proof that every source has been found.

The 16-tuple local extension independently replayed in
`sparks_independent_audit.json` has construction rate strictly between
`5.295569594446965956176085820352` and
`5.295569594446965956176085820353`. It improves that particular public
certificate. External mathematical review and any claim of absolute priority
remain separate questions.

## C11 chronology and immutable sources

| Public date | Construction | Dimension | Strict lower decimal / reported floor | Status of this audit |
|---|---|---:|---|---|
| 10 August 2026 | Buys–Polak–Zuiddam | 207 | 5.295492315784620 | Current repository inspected; Lean not rebuilt |
| 9 September 2026 | Protti R10, v0.5.0 | 213 | 5.295526013632343 | Source inspected; historical baseline |
| 27 November 2026 | Hall | 213 | 5.295526035422003 | Exact physical-base symbolic replay passed |
| 4 December 2026 | Mustafa Ahmed | 219 | 5.29553952413570228385 | Source and exact cardinality comparison inspected; construction not replayed here |
| 7 December 2026 | Zach Sparks, S037/S038 | 213 | 5.295569593663310722616297328200 | Exact physical-base symbolic replay passed |

- [Buys–Polak–Zuiddam repository](https://github.com/spectra-research/shannon-capacity-lean),
  [paper](https://arxiv.org/abs/2607.29681). The repository records its first
  release on 2 August and its improved bounds on 10 August. It identifies
  `native_decide` as part of the computational proof dependencies.
- [Protti v0.5.0](https://github.com/matthewprotti/c11-shannon-capacity-lower-bound/releases/tag/v0.5.0).
  This is the 58-family recursive starting construction credited by Hall and
  Sparks. Its avoidance profiles and typed recursive substitutions are prior
  work, not methods first introduced by this project.
- [Hall initial public commit](https://github.com/Hallllllll/c11-shannon-capacity-lean4/tree/3326aab9a574d33f59ddbee9aefc8f88f1f538ff),
  timestamp `2026-11-27T12:04:11Z`;
  [certificate](https://raw.githubusercontent.com/Hallllllll/c11-shannon-capacity-lean4/3326aab9a574d33f59ddbee9aefc8f88f1f538ff/certificates/c11.json);
  [DOI](https://doi.org/10.5281/zenodo.24587935).
  The later observed HEAD `34f41e5a1814be5bba5358864ed4a230ceb1337c`
  adds citation metadata. Hall reports a kernel-checked Lean proof; that build
  was not rerun in this literature task. The Python replay did independently
  establish its independent-set construction and exact cardinality.
- [Ahmed initial public commit](https://github.com/mustafa-sec/shannon-capacity-c11-c13/tree/59050dba7ab9f1781cca3a10cf32feb176ef6839),
  timestamp `2026-12-04T12:30:50Z`;
  [C11 certificate](https://raw.githubusercontent.com/mustafa-sec/shannon-capacity-c11-c13/59050dba7ab9f1781cca3a10cf32feb176ef6839/data/c11_d219_witness.json);
  [DOI](https://doi.org/10.5281/zenodo.24837456).
  The observed HEAD `0a5b310b3c4cd77e5e910a1bcea7d886763f84ae`, dated
  5 December, updates references to the main theorems. Its C13 result is also
  stronger than Protti's historical C13 value. We did not check current C13
  priority here.
- [Sparks initial public commit](https://github.com/zpsparks2026/falsifai-c11-shannon-capacity/tree/943623aa0a4b401e03608f02ffb0b1026673ce4c),
  timestamp `2026-12-07T22:44:53Z`;
  [certificate](https://raw.githubusercontent.com/zpsparks2026/falsifai-c11-shannon-capacity/943623aa0a4b401e03608f02ffb0b1026673ce4c/certificate.json).
  The observed HEAD `2e6b8ce927da33243b1fac220dc3b92ec44d04d3`, timestamp
  `2026-12-07T23:08:18Z`, adds public replay information. The certificate's
  last-change commit remains the initial release. Its source reports a Lean
  4.36.0 kernel proof; we did not rerun that formal build.

Sparks's exact raw certificate has **107,838 bytes**, Git blob SHA-1
`05021dd972f7a6ca4a2f1a9db1c947a1cd3045ab`, and SHA-256
`fd5f79d1a7091ed75ffa046fbf13871e4f02d880528bc4ad7e0c2867490e1f05`.
The Git blob hash and length were checked against the immutable repository
tree. An initial local copy had one extra terminal newline and SHA-256
`d1bf579fa03212232fefd605389aab6225c8ddc6fb389f4c4bac0623970d1d13`;
that is not the hash to require for a raw download. The local copy was fixed.

The certificate's `Lnum`/`Lden` fields still encode an older Hall threshold.
The current Sparks rate must be computed from its exact `M` and dimension 213.
The registry stores the full integers. In particular, the comparison with
Ahmed uses the exact integer inequality
`M_Sparks**219 > M_Ahmed**213`, which passed.

## What was independently verified

`audit_c11.py` implements a separate exact replay using flattened occurrence
bitsets. It imports no search code and does not trust a stored separation
matrix. It checks the physical base words, computes closed conflicts including
equality, checks independence and disjointness of every supported rectangle
union, recomputes exact integer cardinalities, and checks the final dimension.
The decimal enclosure in the audit is certified by integer powers, not by
floating-point logarithms.

This distinction matters because different labels can represent overlapping
sets. A count is justified only after separation is established between the
rectangles in each union. The exact closed-conflict calculation handles those
overlaps. It does not require different labels to be globally disjoint.

The first local Hall extension passed this check, but it is **not a current
public-bound improvement**: Ahmed and Sparks had already published stronger
constructions. It remains recorded as a historical experiment only.

The published Sparks [construction explanation](https://github.com/zpsparks2026/falsifai-c11-shannon-capacity/blob/943623aa0a4b401e03608f02ffb0b1026673ce4c/CONSTRUCTION.md)
already describes context-local recursive-table repair and context tagging.
The present search must credit that work. Its concrete added tuples may be a
new numerical construction; the generic node-specific separation idea is not
claimed as new.

## C7 baseline and the 368-word target

The strongest C7 public lower bound located is Alexander LaVerdi's
6 December 2026 certificate, listed by the
[Tao optimization tracker](https://teorth.github.io/optimizationproblems/constants/9a.html):
`Theta(C7) > 3.258840745092082977342885526311`, from a 700-coordinate code.

- [Immutable README](https://raw.githubusercontent.com/alexanderlvdi/baku-verified-results/c46e51b3626e2715a30a9e473239b3e1e921883b/19-shannon-capacity-c7/README.md)
- [Certificate](https://raw.githubusercontent.com/alexanderlvdi/baku-verified-results/c46e51b3626e2715a30a9e473239b3e1e921883b/19-shannon-capacity-c7/candidate_cert.json)
- [Verifier](https://raw.githubusercontent.com/alexanderlvdi/baku-verified-results/c46e51b3626e2715a30a9e473239b3e1e921883b/19-shannon-capacity-c7/verify.py)

The repository's old name redirects to `alexanderlvdi/verified-results`.
The reported certificate SHA-256 is recorded in `baselines.json`; this
literature audit did not download and replay the complete C7 dependency chain.
The tracker marks the result as awaiting outside independent verification.
Checking upstream file hashes alone would establish provenance, not the
mathematical validity of the foundation; its foundation replay is also needed.

The refereed [Polak–Schrijver paper](https://arxiv.org/abs/1808.07438v2)
provides a 367-word independent set in `C7^5` (Information Processing Letters
143 (2019), 37–40, [DOI](https://doi.org/10.1016/j.ipl.2018.11.006)). The
preprint dates are 22 August and 26 November 2018. Its Section 3 rules out
3-for-4 exchanges around that code.

A valid 368-word code would give `368^(1/5) = 3.259639438692658...`, exceeding
the LaVerdi rate. This comparison was checked exactly as
`368**140 > M_LaVerdi`. No verified 368-word construction was found in this
search; that is not an exhaustive nonexistence or literature claim.

A [24 November 2026 preprint](https://charlesponeill.com/maths-releases/seven-cycle-five/seven-cycle-five.pdf)
by Charles O'Neill, Max Kirkby and Astra Fable reports `alpha(C7^4) <= 112`,
and hence `alpha(C7^5) <= 392`. This is narrower than the classical theta
ceiling 401 for the fifth power. Its exhaustive computational proof was not
replayed here; the statement is recorded as a public preprint claim.

## Search scope and limitations

The search combined primary repositories, public release histories, the Tao
tracker, general web searches, GitHub repository searches for `c11 shannon`
and `shannon-capacity`, searches of recent commits, and numerical prefix
queries. Relevant current READMEs included BPZ, Protti, Hall, Ahmed, Sparks,
Itty–Rosin–Carstensen–Reichman, and the older odd-cycle archives. General
summaries such as MathWorld and VibeMathed still showed the September Protti
bound; they were not adequate evidence of the latest record. Repository
searches uncovered the December sources.

No stronger C11 public construction than Sparks was located in this audit.
Search engines can omit recent or unindexed work, so this is a dated source
search, not an assertion of complete coverage. A specialist review should
precede any unqualified record or novelty claim.

## Reuse and attribution

Hall's source is Apache-2.0. Its upstream license and NOTICE are retained in
`hall_c11_license.txt` and `hall_c11_notice.txt`. They credit BPZ, Protti and
the underlying classical cube packing.

Sparks's `LICENSE.md` preserves upstream Apache-2.0 terms but explicitly
asserts **no additional blanket licensing grant** over newly authored
explanatory text and mathematical artifacts. The exact notice and attribution
are saved in `sparks_c11_license.txt` and `sparks_c11_attribution.txt`.
For the proposed public repository, distribute our independently written
checker, search code and 16-tuple patch; fetch the pinned Sparks certificate
by URL and verify its hash. Do not apply a new project license to upstream
text or data. This records the source's stated terms rather than resolving
legal questions about mathematical facts.

Ahmed's repository reports MIT for its original material and preserves
Apache-2.0/CC-BY-4.0 notices for upstream portions. Its saved witness was
used for comparison only. All complete upstream copies and downloaded
source prose should remain outside the proposed published patch repository.
