# Sources and rights

This folder distinguishes newly prepared search/verification material from
the mathematical constructions it uses. AI assistance does not transfer
credit for those source constructions to this project.

## C11

- The current baseline is Sparks's public `falsifai-c11-shannon-capacity`
  supplement, immutable revision
  `943623aa0a4b401e03608f02ffb0b1026673ce4c`, root file `certificate.json`.
  Its rights statement is retained in `literature/sparks_c11_license.txt`.
  No additional blanket redistribution license was asserted for all newly
  authored source artifacts. Accordingly the full baseline, downloaded prose,
  and complete derived certificate are ignored by Git. `src/build_candidate.py`
  fetches the immutable data, verifies the hash, and applies our own recorded
  16-tuple patch locally.
- The historical Hall certificate in `theory/c11_baseline.json` is retained
  under the source Apache License 2.0. The license and attribution notice are
  in `literature/hall_c11_license.txt` and `literature/hall_c11_notice.txt`.
  Historical derivatives `c11_dynamic_candidate.json` and
  `c11_internal_candidate.json` modify that certificate's tables; their new
  additions are recorded in the corresponding experiment JSON files.
- Hall's notices credit Matthew Protti's 58-family system and
  Buys--Polak--Zuiddam's framework, and the classical packing construction of
  Baumert--McEliece--Rodemich--Rumsey--Stanley--Taylor. These contributions
  remain prior work.

## C7

- The Polak--Schrijver codeword data are a transcription of the explicit
  mathematical construction in the appendix of arXiv:1808.07438v2,
  published in Information Processing Letters 143 (2019), 37–40.
- The LaVerdi source subtree and upstream support files are fetched by
  `experimental_construction/fetch_upstream.py` at immutable revisions and
  checked against its manifest. They are ignored by Git; no blanket license
  is applied to them. Further source attributions are documented in that
  directory's README and the source files' notices.

## Newly prepared material

The new contribution consists of the 16-tuple patch, independently prepared
search and audit implementations, experiment records, and research exposition.
These were prepared for Sudais Arif with OpenAI Codex. This notice is not a
claim of ownership over upstream code, mathematical results, or source data.
No new general-purpose software license has been selected for this project's
original files; that can be chosen before public release.
