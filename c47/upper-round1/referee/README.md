# Clean-Room AI Referee Record (C47 Upper Round 1)

- **Referee:** Clean-room AI referee on a different model family (**Claude Opus 5.5**, Anthropic) from the producer (**Gemini 4 Neon**). Verdict: `VERDICT: HOLDS WITH CAVEATS`.
- **Not a human or third-party review:** This is a commissioned AI review, not a human review. The asterisk on the [C47 constant page](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/47a.md) stays.
- **Clean-room boundary:** The referee did not read, import, or run any producer code. It read only [sources/producer-report.md](sources/producer-report.md), the certificate [certificates/C47-upper-new.json](../certificates/C47-upper-new.json) (SHA-256 `a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e`), the live [C47 constant page](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/47a.md), Tejasvi Singh Tomar's v5 paper source (commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a`), and Will Kirschenman's repository at commit `c1ead4cfdde623a57d3a60f8b8abe56337095927`.
- **Relativised paths:** Local home and Python-environment paths in the original referee files were relativised before shipping: the virtual-environment `PY=` assignment became `PY=python3` in [REFEREE.md](REFEREE.md) and `PY="${PY:-python3}"` in [run_perturb.sh](run_perturb.sh); the local Python stdlib path in a multiprocessing shutdown warning became `<python-stdlib>` in [logs/run_main.log](logs/run_main.log) and [logs/c4_subset_orig.log](logs/c4_subset_orig.log); and the local producer directory and virtual-environment paths on line 65 of [sources/producer-report.md](sources/producer-report.md) were replaced with `<producer-dir>` and `python3`. All mathematical content, logs, scripts, and hashes of `check_c47u.py`, `c4_subset.py`, and `spot_quad.py` are otherwise verbatim.

## What the referee's own interval checker proved

The referee wrote [check_c47u.py](check_c47u.py) from scratch using only `fractions.Fraction` and 128-bit `python-flint` Arb (zero floats):

- **C1 (global kernel nonnegativity):** proved over the full domain (`1184` cells, `2338` exact Bernstein boxes, zero failures; rigorous, `referee/check_c47u.py`).
- **C2 (unit-diamond obstacle on $D$):** proved over the full domain (`272` cells, `481` exact Bernstein boxes, zero failures; rigorous, `referee/check_c47u.py`).
- **C3 (half-mass below `1149/320`):** proved over the full domain with half-mass `[3.590624918022182182258752852321472757 +/- 2.54e-37]` and rigorous slack `8.2e-8` below `1149/320 = 3.590625` (rigorous, `referee/check_c47u.py`).
- **C4 (generator nonnegativity):** proved on seven knot cells near the origin (`(0,0)`, `(1,1)`, `(2,2)`, `(2,1)`, `(1,0)`, `(3,3)`, `(3,2)`), all with strictly positive lower bounds, and cross-checked its closed forms against direct quadrature at four points ([spot_quad.py](spot_quad.py)). Full-domain C4 was too slow in the referee's first-order checker and therefore **rests on Will Kirschenman's two unmodified verifiers** ([Arb verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_arb.py) and [mpmath verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_mpmath.py), both `ACCEPT`).
- **Perturbations:** both Kirschenman's unmodified [Arb verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_arb.py) and the referee's `check_c47u.py` rejected all six perturbed certificates in [perturb/](perturb/).

## Caveats recorded in REFEREE.md

1. The referee's own C4 check covered only the seven cells listed above; full-domain C4 rests on Kirschenman's two unmodified verifiers.
2. The comparison principle is Lin's, proved in Tomar's unrefereed preprint (Theorem 2.2), and this result has had no human review.
3. The certified slack below `1149/320 = 3.590625` is `8.2e-8` (rigorous, `referee/check_c47u.py`), which is rigorous but small.

## Files in this folder

- [REFEREE.md](REFEREE.md) — full referee report (home path on line 98 relativised)
- [check_c47u.py](check_c47u.py) — float-free `Fraction` + 128-bit Arb referee checker (verbatim)
- [c4_subset.py](c4_subset.py) — C4 subset cell runner (verbatim)
- [spot_quad.py](spot_quad.py) — 4-point direct quadrature formula check (verbatim)
- [run_perturb.sh](run_perturb.sh) — perturbation harness (venv path relativised)
- [perturb/](perturb/) — 6 perturbed certificates and referee checker logs
- [kir_runs/](kir_runs/) — referee's runs of Kirschenman's unmodified verifiers
- [logs/](logs/) — referee's main and subset run logs (stdlib warning path relativised)
- [sources/producer-report.md](sources/producer-report.md) — producer report read by the referee (home path on line 65 relativised)

- **Numbering erratum (added at release, 1 Dec 2026):** [REFEREE.md](REFEREE.md) cites Tomar's comparison principle as "Theorem 2.1" and the closed forms as "Lemmas 3.2-3.5". In [Tomar's paper source](https://github.com/tejasvi/square-maximal-weak-type/blob/3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a/paper/main.tex), theorems share the equation counter, so the principle is Theorem 2.2 and the lemmas are 3.1, 3.2 and 3.4–3.6. The referee's line reference (lines 135-137) and the statement it quotes are correct; only the numbers are off. REFEREE.md is kept byte for byte.
