# C47 (Centered Hardy–Littlewood Maximal Constant for Squares in R^2) — Upper Round 1 Certificate

$C_{47} = c_2$ is the optimal weak-type $(1,1)$ constant of the centered Hardy–Littlewood maximal operator associated to axis-parallel squares in $\mathbb{R}^2$: the smallest constant $c_2$ such that for every integrable function $f$ on the plane and every positive threshold $\alpha$, $\alpha$ times the Lebesgue measure of the level set where the maximal function reaches $\alpha$ is bounded above by $c_2$ times the $L^1$ norm of $f$.

The candidate upper bound is **C47 <= 1149/320 = 3.590625** (rigorous 128-bit interval arithmetic for C1, C2, and C3 in `referee/check_c47u.py`, plus full-domain C1–C4 acceptance by Will Kirschenman's unmodified Arb and mpmath verifiers).

Exact margins below prior upper-bound rows on the C47 page (rigorous exact subtraction, `comparison.py`):

- **0.000244** (`61/250000`) below Will Kirschenman's `[Kir2026]` table record `3590869/1000000` (`3.590869`).
- **0.000605** (`121/200000`) below Tejasvi Singh Tomar's `[Tom2026]` row `3.59123`.
- **0.288375** (`2307/8000`) below Yongxi Lin's `[Lin2026]` unasterisked Lean-certified bound `3.879`.

## Summary of the certificate

This round adds no new analytic lemma. The theorem is Yongxi Lin's comparison principle as proved in Tejasvi Singh Tomar's preprint (Theorem 2.1, v5, not peer reviewed), paired with Will Kirschenman's `[Kir2026]` verifier framework, unchanged and unrefereed (see [PROOF.md](PROOF.md)).

The certificate [certificates/C47-upper-new.json](certificates/C47-upper-new.json) (SHA-256 `a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e`) keeps the fractional-Laplacian exponent, cutoff radius, and spline grid spacing unchanged from `[Tom2026]` and `[Kir2026]` and re-optimises only the radial coefficient and spline weights (rigorous exact parameter check, `comparison.py`):

- Unchanged grid and generator parameters: `alpha = 47/40`, `R = 33/20`, `h = 1/32` (rigorous, `comparison.py`).
- Re-optimised kernel parameters: radial coefficient `c = 179929097/100000000` and `1076` exact rational spline weights `a[i,j]` with maximum knot index `65` (rigorous, `comparison.py`).
- Certified half-mass enclosure: `[3.590624918022182182258752852321472757 +/- 2.54e-37]` (rigorous, `referee/check_c47u.py`), leaving a rigorous slack of `8.2e-8` below `1149/320 = 3.590625` (rigorous, `referee/check_c47u.py`).

## Verification and caveats

- **Kirschenman's unmodified Arb and mpmath verifiers:** cloned from commit `c1ead4cfdde623a57d3a60f8b8abe56337095927` of [Kirschenman's repository](https://github.com/willk30/optimization-certificates/tree/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper) ([Arb verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_arb.py) and [mpmath verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_mpmath.py), external sources, not shipped in this packet). Both accept [certificates/C47-upper-new.json](certificates/C47-upper-new.json) across the full domain (C1, C2 including the $2^{-28}$-extended obstacle, C3, and C4: `33248` Arb boxes and `41877` `mpmath.iv` boxes).
- **Clean-room AI referee ([referee/README.md](referee/README.md), [referee/REFEREE.md](referee/REFEREE.md)):** Claude Opus 5.5, cross-family to the Gemini 4 Neon producer, returned `HOLDS WITH CAVEATS`. Its own float-free `Fraction` + 128-bit Arb checker ([referee/check_c47u.py](referee/check_c47u.py)) proved C1, C2, and C3 over the full domain and C4 on seven knot cells near the origin, and rejected all six perturbations. Full-domain C4 rests on Kirschenman's two unmodified verifiers.
- **Unrefereed theorem and AI review:** Lin's comparison principle as proved in Tomar's preprint (Theorem 2.1) and Kirschenman's verifier framework are unchanged and unrefereed, and this submission has had no human review; the asterisk on the C47 table stays.

## Contents

- [PROOF.md](PROOF.md) — analytic basis and scope of this round
- [CREDITS.md](CREDITS.md) — attribution chain
- [PRIOR_ART.md](PRIOR_ART.md) — scoreboard and baseline check
- [REPRODUCE.md](REPRODUCE.md) — exact reproduction commands
- [certificates/C47-upper-new.json](certificates/C47-upper-new.json) — exact rational certificate
- [comparison.py](comparison.py) — exact rational parameter and margin check
- [referee/](referee/README.md) — clean-room AI referee report, interval-only checker, perturbations, and logs
- [release_validation/](release_validation/) — replay logs and timing outputs from the release copy
