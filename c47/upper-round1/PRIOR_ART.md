# Prior Art: C47 Upper Bound (Centered Hardy–Littlewood Maximal Constant for Squares in R^2)

Checked: 2026-12-01 (05:03 EST / 10:03 UTC).

## 1. Live Scoreboard

- **Official table:** [constants/47a.md](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/47a.md) at `main` commit `8a8e5dcb30960214023bb6597c82504662cbc988` (cloned fresh 2026-12-01).
- **Open pull requests touching `constants/47a.md`:** none. All 9 open pull requests on `main` (#381, #493, #494, #495, #496, #497, #498, #499, #500) target other constants (`21a`, `12a`, `1b`, `89d`, `1a`, `22a`/`22b`, `55a`, `68a`, `1d`).
- **Latest merged PR touching `constants/47a.md`:** #468 (2026-11-29), consolidating #423 (`3.590869*`, `[Kir2026]`) and #321 (`3.59123*`, `[Tom2026]`).
- **Current upper-bound rows on `constants/47a.md`:**
  1. `9` (`[Tao2006]`): standard $3^d$ Vitali covering.
  2. `4` (`[Tao2010]`): sharpened $2^d$ Vitali covering.
  3. `3.879` (`[Lin2026]`): Yongxi Lin, Cauchy-generator kernel comparison principle, Lean 4 formalized (`CoolRmal/centered-maximal-constant`, commit `8e1ee3d`, `PALOMAR-2026-09-19-000002`). Strongest certified (unasterisked) upper bound.
  4. `3.59123*` (`[Tom2026]`): Tejasvi Singh Tomar, preprint v5 (October 2026, not peer reviewed; [v5 source](https://github.com/tejasvi/square-maximal-weak-type/tree/3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a), commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a`). Fractional-Laplacian generator with $\alpha = 47/40$, $R = 33/20$, $h = 1/32$, spline-plus-radial comparison kernel, certified half-mass approximately `3.5912243275064523`.
  5. `3.590869*` (`[Kir2026]`): Will Kirschenman (`willk30`, PR #423 and consolidation PR #468; [pinned source](https://github.com/willk30/optimization-certificates/tree/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper), commit `c1ead4cfdde623a57d3a60f8b8abe56337095927`, 26–27 November 2026). Exact `1000000/1000099` rescaling of `[Tom2026]`'s fixed kernel, proving $C_{47} = c_2 < 3590869/1000000 = 3.590869$ with certified half-mass `3.59086883149213462394...` and obstacle margin $K_0 \ge 1 + 2^{-28}$ on $0 < r \le 1 + 2^{-28}$, certified by dual `python-flint` Arb (`verify_arb.py`) and `mpmath.iv` (`verify_mpmath.py`) verifiers. Strongest proposed (asterisked) upper bound on the live table.

## 2. Public Code and Literature Check

- **Will Kirschenman's repository:** head `5ce59e3` (2026-11-29) has zero changes under `c47-upper/` since `c1ead4cfdde623a57d3a60f8b8abe56337095927`.
- **Tejasvi Singh Tomar's repository:** pinned commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a` (2026-10-28, v5 preprint).
- **Yongxi Lin's repository:** `CoolRmal/centered-maximal-constant` at commit `8e1ee3d` (`3.879` Lean 4 formalization).
- **Existing `c47/` in `rpinho/math-certificates`:** contains only lower-bound rounds (`round1`, `round2`, `round5`–`round9`). No upper-bound packet exists yet; this release adds `c47/upper-round1/`.

## 3. Baseline and Novelty

- **Best known upper bound on the live table:** `3590869/1000000 = 3.590869*` (`[Kir2026]`; unasterisked record `3.879`, `[Lin2026]`).
- **Baseline reproduction:** `[Kir2026]`'s unmodified `verify_arb.py` and `verify_mpmath.py` were replayed by the producer on `[Kir2026]`'s `C47-upper.json` (returning `3.59086883149213462394370759 +/- 5.19e-27`), and both unmodified verifiers are replayed on the release copy of this round's certificate (`release_validation/`).
- **New bound packaged here:** `1149/320 = 3.590625*`, strictly below `[Kir2026]`'s `3.590869*` by `61/250000 = 0.000244` and below `[Tom2026]`'s `3.59123*` by `605/1000000 = 0.000605` (and `0.288375` below `[Lin2026]`'s `3.879`), under the same definition and the same `[Lin2026]`/`[Tom2026]` comparison principle.
