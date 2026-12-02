# Prior art and source refresh

Refreshed 30 November 2026 (UTC) by public API reads and Git fetches; the raw record is [sources/refresh.json](sources/refresh.json).

## The live table

teorth/optimizationproblems main at 9044ccaf94ae1f0db5b549027462239bba32e0bf. PR #468 (merged 29 November 2026) consolidated #321, #341, #350, #392, #401, #405 and #423 into constants/47a.md. The strongest proposed lower bound on the page is Charles Weill's >1.7069150840375* [Wei2026]; the strongest certified (unasterisked) lower bound is Lin's Φ ≈ 1.6855099933. My round 9 is the row [Pinho2026b], 1.7055913150*.

Open pull requests: none of the open PRs touches constants/47a.md (full file lists in sources/refresh.json).

## The record this round builds on

- Weill [Wei2026], [cweill/c47-lower-bound@0f9cffe](https://github.com/cweill/c47-lower-bound/tree/0f9cffe50585f3d41cac46055f739dba47931c71), head unchanged since 27 November 2026: 3,537 atoms, 9,308 witnesses. His public certificate gives the exact periodic ratio in [sources/intermediate-history.json](sources/intermediate-history.json), reproduced by my round-9 verify_exact.py and by his own checker before this round started.
- Röhrig [R2026d] (#392), [AndreRoehrig/optimization-constants-certificates@812a0aa](https://github.com/AndreRoehrig/optimization-constants-certificates/blob/812a0aa62e5ca32d6c3d09efa98045dca0bc6489/notes/c47.md): the 452-atom measure Weill grew from.
- Tomar, [v5, Section 6, Lemma 6.2](https://doi.org/10.5281/zenodo.23716077), following Lin: the finite-periodic argument; source head 3af09fc unchanged.

## Other searches

GitHub code search for the certificate format string c47-witness-rectangles-v1 finds only Weill's repository and ours. The AI-lab and agent result repositories (BakeLab/Epi-results, google-deepmind alphaevolve_results, openai/math, kisonecat/openai-math, plasma-ai/erdos) have no C47 lower-bound file. An arXiv query for recent weak-type maximal-operator papers on squares found nothing newer than Tomar. The search is scoped, not exhaustive.

## What did not work in this round

Mass moves: each atom lies in thousands of witness boxes, so a mass change moves thousands of rectangles; a gradient-plus-line-search variant gained about 10^-9 per iteration and was dropped. Greedy single-atom insertion into the largest uncovered pieces found 0 profitable insertions in the 6,000 largest pieces. Both are recorded in the producer's notes; neither enters the certificate.

## 1 December 2026 (New York)

The current table at main 8a8e5dcb still lists Weill's lower row. Only the upper-bound PR 501 edits 47a among the 18 open PRs checked. The current referee reproduced the public Weill baseline using all 9,308 witnesses. See its [dated search and sources](referee/PRIOR_ART.md) and [baseline output](referee/baseline_result.json).
