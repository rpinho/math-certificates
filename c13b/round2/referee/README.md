# Clean-Room AI Referee Record (C13b Round 2)

- **Referee:** Clean-room AI referee on a different model family (**Claude Opus 5.5**, Anthropic) from the producer (**Gemini 4 Neon**). Verdict: `VERDICT: HOLDS`.
- **Not a human or third-party review:** This is a commissioned AI review, not a human review. The asterisk on the [C13b constant page](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/13b.md) stays.
- **Clean-room boundary:** The referee did not read, import, or run any producer code. It read only [sources/producer-report.md](sources/producer-report.md), the certificate [certificates/cert_c3579_083670.bin.gz](../certificates/cert_c3579_083670.bin.gz) (SHA-256 `dd89178090acc6d68d1d6ecf4249ae3b8d398507964869f2c70de35e826baf73`) and header [certificates/cert_c3579_083670.hdr.json](../certificates/cert_c3579_083670.hdr.json) (SHA-256 `191342fc774288cfd920603f98c6fc1578eeb75abc8ff8657456efd0c4140637`), the live [C13b constant page](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/13b.md), and Will Kirschenman's repository at commit `c6c6d4ebd679498c44b696d068f20d947310f642`.
- **Relativised paths:** Local home and Python-environment paths in the original referee files were relativised before shipping: the virtual-environment Python path on line 79 of [REFEREE.md](REFEREE.md) became `python3`; `PY=` on line 3 of [run_ptb.sh](run_ptb.sh) became `PY="${PY:-python3}"`; and the local Python stdlib path in multiprocessing shutdown tracebacks in [logs/ptb_P2_tau08368_kirarb.log](logs/ptb_P2_tau08368_kirarb.log), [logs/ptb_P3_rot9short_kirarb.log](logs/ptb_P3_rot9short_kirarb.log), and [logs/ptb_P4_body11_kirarb.log](logs/ptb_P4_body11_kirarb.log) became `<python-stdlib>`. All mathematical content, results, and the scripts [referee_check.py](referee_check.py) and [perturb.py](perturb.py) are verbatim.

## What the referee's own checker and verifiers proved

- **Analytic checks:** Re-derived Kirschenman's reduction (Lemmas 1.1–4.1) for five bodies $(D, B_3, B_5, B_7, B_9)$ and $T = 27/128$, and confirmed that sub-body witnesses (such as $D + B_9$ alone) are valid instances of Lemma 3.2.
- **Global domain and cut-off checks:** Proved the rotation domains exactly via $\pi < 22/7$ (positive rational margins `3/4480`, `73/50176`, and `13/16128`) and proved $f(d_n(27/128))$ strictly exceeds `8367/10000` for $n \in \{3, 5, 7, 9\}$ (smallest `0.838951818719` at $n = 3$).
- **Own checker ([referee_check.py](referee_check.py)):** Float-free `Fraction` + 128-bit `python-flint` Arb checker written from scratch. Covers all **2,432,400 leaves** (4,864,799 nodes, 0 excluded leaves, exact partition $\sum 2^{-\text{depth}} = 1$) with **0 failures** and minimum certified leaf lower bound `0.8367002002470554` (margin `2.0025e-7` over `8367/10000`).
- **Kirschenman's unmodified verifiers:** Both [Kirschenman's Arb verifier](https://github.com/willk30/optimization-certificates/blob/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower/verify/verify_arb.py) (128-bit Arb, 0 failures, min `0.8367002002470554`) and [Kirschenman's MPFR verifier](https://github.com/willk30/optimization-certificates/blob/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower/verify/verify_mpfr.c) (160-bit MPFR, 0 failures, min `0.836700200247`) pass on the full certificate.
- **Perturbations ([perturb.py](perturb.py), [run_ptb.sh](run_ptb.sh), [logs/ptb_summary.txt](logs/ptb_summary.txt)):** Four perturbations (P1 dropped leaf, P2 $\tau$ raised to `523/625 = 0.8368`, P3 $B_9$ rotation range shrunk below $2\pi/9$, P4 $B_9 \to B_{11}$) are rejected by `referee_check.py` and by Kirschenman's Arb verifier; Kirschenman's MPFR verifier rejects P1.

## Producer description errors flagged by the referee (no effect on validity)

The referee identified two discrepancies in the producer's notes/metadata, neither of which affects certificate validity:

1. **Header `search_stats.nodes`:** The unused metadata field `search_stats.nodes` in `cert_c3579_083670.hdr.json` records `4862904`, whereas a full binary tree with 2,432,400 leaves has exactly 4,864,799 nodes (confirmed by every tree walk). The header file is shipped byte-identical to preserve its SHA-256 hash; all release documentation uses the true count 4,864,799.
2. **Leaf-type breakdown:** The producer's report described `1,787,700` five-body leaves including `173,856` two-body $(D+B_9)$ leaves. The referee's per-leaf decode shows 1,612,897 leaves using all five bodies, 644,700 leaves never using $B_9$, and 174,803 leaves using $B_9$ without all five (of which 173,856 use $D+B_9$ only), summing to 2,432,400.

## Files in this folder

- [REFEREE.md](REFEREE.md) — full referee report (line 79 Python path relativised)
- [referee_check.py](referee_check.py) — float-free `Fraction` + 128-bit Arb referee checker (verbatim)
- [perturb.py](perturb.py) — perturbation generator (verbatim)
- [run_ptb.sh](run_ptb.sh) — perturbation harness (line 3 Python path relativised)
- [PRIOR_ART.md](PRIOR_ART.md) — referee's prior-art check (verbatim)
- [logs/](logs/) — referee main, Kirschenman verifier, and perturbation logs (stdlib traceback paths relativised in three `kirarb` perturbation logs)
- [sources/producer-report.md](sources/producer-report.md) — producer report read by the referee (verbatim)
