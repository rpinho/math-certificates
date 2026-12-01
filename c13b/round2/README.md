# C13b (Lebesgue's Universal Covering Constant) — Round 2 Certificate

$C_{13b}$ is Lebesgue's universal covering constant: the least area of a convex planar set $\Omega$ that contains a congruent copy of every planar set of diameter $1$.

The candidate lower bound is **C13b > 8367/10000 = 0.83670** (rigorous 128-bit Arb and exact `Fraction` verification across all 2,432,400 leaves by `referee/referee_check.py`, plus full verification by Will Kirschenman's unmodified Arb and MPFR verifiers).

Exact margins over prior lower bounds (checked in exact rational arithmetic by `comparison.py`):

- **0.00025** (`1/4000`) above Will Kirschenman's `[Kir2026]` table record `16729/20000` (`0.83645*`) on the C13b page.
- **0.00010** (`1/10000`) above Tejasvi Singh Tomar's five-body bound `0.8366`, public since 21 Oct 2026 (Zenodo [doi:10.5281/zenodo.23509970](https://doi.org/10.5281/zenodo.23509970), version 3 onward; current version 10, record `24644666`), not yet listed on `constants/13b.md`.
- **0.0023** (`23/10000`) above Ujjwal Mishra's `[M2026]` row `0.8344*` on the C13b page.
- **0.0047** (`47/10000`) above Peter Brass and Mehrbod Sharifi's `[BS2005]` unasterisked row `0.832` on the C13b page.

## Summary of the certificate

This certificate adds no new analytic method. The method is Tomar's (his five-body paper) as written up by Will Kirschenman `[Kir2026]` for four bodies; this certificate uses Kirschenman's reduction, certificate format, and verifiers (unrefereed, [PROOF.md](PROOF.md)) with the five bodies Tomar certified (proposed as test sets by Gibbs), with the numerical minimum for these bodies about `0.83730` (Tomar's paper), so this family cannot go much further. The bodies are $(D, B_3, B_5, B_7, B_9)$ — the unit-diameter disc plus regular Reuleaux $3$-, $5$-, $7$-, and $9$-gons of constant width $1$ — with exact dyadic translation cut-off $T = 27/128$ (`0.2109375`), arc grid $K = 32$ (744 arc points), and disc grid $M = 65536$.

The certificate consists of [certificates/cert_c3579_083670.bin.gz](certificates/cert_c3579_083670.bin.gz) (84,394,808 bytes compressed, under GitHub's 100 MB file limit; 858,154,897 bytes uncompressed; SHA-256 `dd89178090acc6d68d1d6ecf4249ae3b8d398507964869f2c70de35e826baf73`) and its exact rational header [certificates/cert_c3579_083670.hdr.json](certificates/cert_c3579_083670.hdr.json) (SHA-256 `191342fc774288cfd920603f98c6fc1578eeb75abc8ff8657456efd0c4140637`):

- **11-dimensional parameter domain:** translation coordinates in $[-27/128, 27/128]$ (with $y_3 \in [0, 27/128]$ by reflection symmetry), and rotation coordinates in $[0, 161/128]$ for $B_5$, $[0, 921/1024]$ for $B_7$, and $[0, 179/256]$ for $B_9$.
- **Tree size:** 4,864,799 nodes and 2,432,400 leaves (all 2,432,400 Taylor leaves, 0 excluded leaves, max depth 87), forming an exact partition of the 11-dimensional box (exact sum $\sum 2^{-\text{depth}} = 1$).
- **Minimum certified leaf lower bound:** `0.8367002002470554` (margin `2.0025e-7` above `8367/10000 = 0.83670`), agreed by all three release-replay checkers.
- **Exclusion cut-off at $T = 27/128$:** $f(d_n(27/128)) \ge 0.838951818719 > 8367/10000$ for all $n \in \{3, 5, 7, 9\}$ (smallest margin `0.00225` at $n = 3$).

## Verification and caveats

- **Kirschenman's unmodified verifiers:** cloned from commit `c6c6d4ebd679498c44b696d068f20d947310f642` of [Kirschenman's repository](https://github.com/willk30/optimization-certificates/tree/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower) ([Arb verifier](https://github.com/willk30/optimization-certificates/blob/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower/verify/verify_arb.py) and [MPFR verifier](https://github.com/willk30/optimization-certificates/blob/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower/verify/verify_mpfr.c), external sources, never shipped in this packet). Both pass all 2,432,400 leaves with 0 failures (128-bit Arb and 160-bit MPFR).
- **Clean-room AI referee ([referee/README.md](referee/README.md), [referee/REFEREE.md](referee/REFEREE.md)):** Claude Opus 5.5, on a different model family from the Gemini 4 Neon producer, returned `VERDICT: HOLDS`. Its own float-free `Fraction` + 128-bit Arb checker ([referee/referee_check.py](referee/referee_check.py)) checks all 2,432,400 leaves with 0 failures, proves the rotation ranges exactly via $\pi < 22/7$, proves the exclusion cut-off for $T = 27/128$ and $B_9$, and rejects all four perturbations. The referee also flagged two non-validity description errors in the producer's notes (the unused header field `search_stats.nodes` says `4862904` instead of the walked `4864799`, and the producer's leaf-type breakdown overcounted five-body leaves); see [referee/README.md](referee/README.md).
- **Unrefereed theorem and AI review:** Kirschenman's analytic reduction (`PROOF.md`) is unchanged and unrefereed, and this submission has had AI review rather than third-party human review; the asterisk on the C13b table stays.

## Contents

- [PROOF.md](PROOF.md) — analytic basis, exact lemma citations, and scope of this round
- [CREDITS.md](CREDITS.md) — attribution chain
- [PRIOR_ART.md](PRIOR_ART.md) — scoreboard and baseline check
- [REPRODUCE.md](REPRODUCE.md) — exact reproduction commands
- [certificates/](certificates/) — gzipped binary certificate and exact rational header (unmodified bytes)
- [comparison.py](comparison.py) — exact rational check of header parameters, rotation bounds, and margins
- [referee/](referee/README.md) — clean-room AI referee report, interval-only checker, perturbations, and logs
- [producer/](producer/) — producer's `verify_indep.c`, `run_controls.py`, and run logs (for archival record; not part of the release replay path)
- [release_validation/](release_validation/) — replay logs and `/usr/bin/time -l` measurements on the release copy
