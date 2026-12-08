C7 PHYSICAL-FACTOR EXPERIMENTS (8 DECEMBER 2026)

Outcome: no new C7 bound was found in this branch.

Baseline reproduced:
  Alexander LaVerdi's exact dimension-700 certificate, whose root has the strict
  lower endpoint 3.258840745092082977342885526311.
  https://github.com/alexanderlvdi/verified-results/tree/c46e51b3626e2715a30a9e473239b3e1e921883b/19-shannon-capacity-c7
  (The repository was previously named baku-verified-results.)

The unmodified published verifier and its four negative controls passed.
See upstream_replay.log. This reproduction uses the construction framework
asserted and implemented upstream; it is not an independent proof of every
Gao/BPZ/Tandon theorem on which that framework rests.

Experiments:
  1. search_factor_extensions.py scanned all 174,301 physical-factor positions
     across side books 3 through 9, grouped into 1,428 distinct separation
     constraints. No position admits adding a point to its existing factor
     while preserving separation from all unchanged side rectangles.
  2. optimize_single_swaps.py searched all one-point exchanges within those
     constraints that could strictly increase Q while preserving J. No such
     move was found. The search class does not include coupled changes in
     multiple positions, multi-point exchanges, changes in J, or outer layouts.
  3. optimize_two_swaps.py then exhaustively tested two-point exchanges within
     each factor of size at most 26 under the same rectangle constraints,
     preserving J and looking for a strict Q increase. No such move was found.
     Exchanges in larger factors and coordinated multi-position changes were
     not covered by this third search.

Reproduce from this directory with standard Python 3:
  python3 fetch_upstream.py
  python3 upstream_laverdi/verify.py
  python3 search_factor_extensions.py
  python3 optimize_single_swaps.py
  python3 optimize_two_swaps.py

The independent search implementation uses bitset neighborhoods of C7^5.
For a target factor position, it intersects the conflict masks of all other
positions. Those remaining rows must be separated by the target position.
This determines exactly which factors the replacement must avoid. Every
point of C7^5 is tested implicitly through integer bitsets.

Attribution and redistribution:
  The upstream_laverdi directory contains unchanged third-party certificate
  data and verifier, pinned above. It must not be attributed to Sudais Arif.
  The search scripts in this directory were prepared with OpenAI Codex.
  No license for the LaVerdi files was found in the downloaded subtree.
  Do not apply a blanket project license to these files. The local .gitignore
  excludes the third-party directory from public upload. fetch_upstream.py and
  upstream_manifest.json retrieve and verify all nine files for reproduction. The upstream certificate itself
  cites LVfa/Sparks, Inan, BPZ, Tandon and related constructions.

The early downloaded inan_verify.py was only inspected for orientation;
it was not used or executed in the final experiments. Its source is
https://github.com/emirhaninan/shannon-capacity-c7/blob/main/c7/verify.py
and the Inan repository states CC BY 4.0, except listed third-party files.
