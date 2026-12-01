RESULT: yes
Shipped: Certified upper bound C47 < 1149/320 = 3.590625 (exact certified half-mass 3.5906249180221821822587528523..., strictly 0.00024391347... below [Kir2026]'s 3.59086883149213462394... and 0.000244 below 3.590869), verified by three independent interval checkers (unmodified Kir2026 Arb, unmodified Kir2026 mpmath.iv, and a freshly written independent mpmath.iv verifier), 9/9 63-digit quadrature spot checks, and 8/8 negative controls.
NEW: yes

## Headline Result

We prove that the weak-type $(1,1)$ constant $C_{47} = c_2$ of the centered Hardy–Littlewood maximal operator for axis-parallel squares in $\mathbb{R}^2$ satisfies
$$C_{47} < \frac{1149}{320} = 3.590625,$$
with certified half-mass
$$\frac{1}{2}\int_{\mathbb{R}^2} K_0(u,v)\,du\,dv = 3.5906249180221821822587528523\ldots$$

- **Previous record ([Kir2026])**: $C_{47} < 3590869/1000000 = 3.590869$ (certified half-mass $3.59086883149213462394370759\ldots$).
- **Improvement**:
  - Claimed rational bound: $3590869/1000000 - 1149/320 = 61/250000 = 0.000244$ ($244\times 10^{-6}$).
  - Certified half-mass: $0.00024391346995244168\ldots$ below [Kir2026] and $0.000599409484270163\ldots$ below [Tom2026] ($3.5912243275064523\ldots$).
- **Certificate file**: [certs/C47-upper-new.json](certs/C47-upper-new.json) (34 KB, 1,076 exact rational spline coefficients with clean denominators dividing $10^8$, $\alpha = 47/40$, $R = 33/20$, $h = 1/32$, $c = 179929097/100000000$).
  - SHA-256: `a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e`.
- **No statistical holdout applies**: This is an exact deterministic continuum inequality certificate ($K_0 \ge 0$ everywhere, $K_0 \ge 1 + 2^{-28}$ on $0 < |u|+|v| \le 1 + 2^{-28}$, $\frac{1}{2}\int K_0 < 1149/320$, and $AK_0 \ge 0$ away from $0$, combined with Kirschenman's $C^2$-tapered axis representative for extended-real pointwise and distributional positivity in Lin's comparison principle).

## Verification Status

All three independent interval checkers accept [certs/C47-upper-new.json](certs/C47-upper-new.json) and agree on the certified half-mass to 27+ decimal digits:

| Verifier | Arithmetic / Method | C3 Half-Mass Enclosure | C1 Boxes (max depth) | C2 Boxes (max depth) | C4 Boxes (max depth) | Wall Time | Peak RSS | Result |
|---|---|---|---|---|---|---|---|---|
| [Kir2026] `verify_arb.py` (unmodified) | `python-flint` 96-bit Arb + Bernstein control nets + Arb `hypgeom_2f1` | `[3.590624918022182182258752852 +/- 7.64e-28]` | 2,275 (8) | 3,322 (5) | 33,248 (9) | 32.5 s | 168 MB | **ACCEPT** |
| [Kir2026] `verify_mpmath.py` (unmodified) | `mpmath.iv` + outward-rounded $2^{-172}$ integer hot loop | `[3.5906249180221821822587528523214727..., ...]` | 8,069 (24) | 54,060 (17) | 41,877 (20) | 171.8 s | 254 MB | **ACCEPT** |
| Independent [verify/verify_independent.py](verify/verify_independent.py) (written from scratch) | `mpmath.iv` (28 dps) + centered power-basis Taylor + corner Horner nonnegativity + convexity tangent minorants (interior $A\Psi$) + monotone mean-value gradient enclosures (exterior $A\Psi$), no `flint`, no Bernstein nets | `[3.5906249180221821822587528520..., 3.5906249180221821822587528527...]` | 9,446 (10) | 2,734 (5) | 160,742 (10) | 1,178.1 s (4 workers) | 211 MB | **ACCEPT** |
| [Kir2026] `spot_checks.py` (unmodified) | Direct 63-digit mpmath quadrature of the defining second-difference integral | 9/9 points: `AK > 0`, max `absolute_difference = 2.54e-57` (`tol = 1e-38`) | — | — | — | 195 s | — | **PASS** |

### Baseline Reproductions & Negative Controls

1. **[Kir2026] baseline reproduction**:
   - Unmodified `refs/kir2026/c47-upper/verify/replay.sh`: `REPLAY PASS` (Arb: 26,313 C4 boxes, `3.59086883149213462394370759 +/- 5.19e-27`; mpmath: 33,769 C4 boxes; 9/9 quadrature `< 2.6e-57`; 8/8 Kir2026 controls; peak RSS 225 MB).
   - Our independent [verify/verify_independent.py](verify/verify_independent.py) on `refs/kir2026/c47-upper/results/C47-upper.json`: `ACCEPT` (C1: 9,577, C2: 4,250, C4: 116,514 boxes; peak RSS 195 MB).
2. **[Lin2026] baseline reproduction**:
   - Exact rational half-mass for $R = 3797/2000$, $\varepsilon = 159411/200000$: $R^2/(R-1) - \varepsilon/6 = 2787954611/718800000 = 3.8786235545353365\ldots < 3.879$.
3. **Negative controls** ([verify/run_controls.py](verify/run_controls.py) on `certs/C47-upper-new.json`, **8/8 rejected by both `verify_arb.py` and `verify_independent.py`**):
   - `NC1_C1_neg_far` (C1): negative far spline weight `-1` at `(max_i+4, max_i+4)` -> rejected by both.
   - `NC2_C2_obstacle_dip` (C2): decrease obstacle-boundary weight `a[16,16]` by `1/5` -> rejected by both.
   - `NC3_C2_downscale` (C2): global `999/1000` downscale violating extended obstacle $K_0 \ge 1 + 2^{-28}$ -> rejected by both.
   - `NC4_C3_bound_too_low` (C3): claim `bound = 7/2 = 3.5` below half-mass -> rejected by both.
   - `NC5_C4_interior_gen` (C4): bump interior weight `a[1,0]` by `+5` -> both rejected exact box `(1, 0, 233/128, 1865/1024, 1/4, 257/1024)`.
   - `NC6_C4_exterior_gen` (C4): perturb exterior weight `a[48,3]` by `-1/20` -> both rejected exact box `(11, 3, 737/64, 11793/1024, 3493/1024, 1747/512)`.
   - `NC7_invalid_c` (C3): `c = -1` -> rejected by both.
   - `NC8_invalid_alpha` (C3): `alpha = 2` -> rejected by both.

## Method & Search Summary (Including Failed Experiments)

Building on [Lin2026], [Tom2026], and [Kir2026]:
1. **Parameter sweeps** ([search/fast_sweep.py](search/fast_sweep.py)):
   - Support radius sweep at $h = 1/16$: $r_{\text{supp}} \in \{2.00, 2.25, 2.50, 3.00\}$ all gave identical LP optimum $3.595388$, confirming the optimal kernel is compactly supported inside $r \le 2.0$ (allowing us to shrink support from Tomar's $2.25$ to $2.1$, reducing variable count from $1,369$ to $1,191$).
   - Coarse and fine $(\alpha, R)$ sweeps at $h = 1/16$ ($\alpha \in [1.05, 1.40]$, $R \in [1.45, 2.40]$): clear valley around $\alpha = 47/40 = 1.175$, $R \in [1.65, 1.68]$ ($3.59525$ at $R = 1.68$ vs $3.59536$ at $R = 1.65$). However, at $h = 1/32$ with Bernstein constraints, $R = 42/25 = 1.68$ (`task-365`) rose to $3.591358$ at `it 1` (worse than $R = 33/20 = 1.65$ at $3.590419$) and was terminated.
   - Grid spacing sweep at $(1.175, 1.65)$: $h = 1/16 \to 3.595172$; $h = 1/24 \to 3.590948$; $h = 1/32 \to 3.590499$ (before pit scan/cert).
2. **LP optimization with zoomed valley-argmin Arb certification loop** ([search/optimize_and_certify.py](search/optimize_and_certify.py)):
   - Warm-seeded from [Kir2026] with Bernstein $K$-rows (`bsub=2`), geometric origin-ring $A$-points ($r$ down to $2^{-8} h/4$), and HiGHS IPM + dual-simplex cutting planes.
   - Tightened margins relative to [Tom2026] (`etaK = 5e-6`, `etaA = 0.001`, `etaA2 = 0.00025`, `mu0 = 0.01`), followed by 8-round dense pit scan (`df = h/16`, converging to 0 dips) and an automated Arb feedback loop that locates the exact valley minimum inside each failing C4 cell via a $25\times 25$ grid plus $9\times 9$ local zoom ($\pm 0.05 h$).
   - **Failed / superseded experiments**:
     - Two-level $h_c = 1/32, h = 1/64$ with fine band $[0.92, 1.08]$ (1,551 vars, `task-400`): reached $3.564278$ at `it 0` (`t = 862.7s`), but dual-simplex re-solve on `it 1` stalled >35 min and was terminated.
     - Run 1b (`etaA = 5e-4`, `task-419`): reached $3.590529$ with `C1 = 0, C2 = 0`, but left a narrow $-0.073$ valley of width $\sim h/40$ in cell `(7, 5)` that slipped between $9\times 9$ grid points. Upgrading to $25\times 25$ + $9\times 9$ zoom resolved all interior and exterior valleys in 11 rounds (`task-580`, peak RSS 2.04 GB, 30.5 min total).
     - Run 1c (`task-491`): hit LP infeasibility on Round 5 due to adding `rhs = 2e-6` on zero-support outer C1 cells; fixed by using `rhs = 0.0` inside `r_supp` and applying Tomar's $+2\times 10^{-7}$ lift to the 55 C1-boundary classes once `C4 = 0`.

## Reproduction Commands

From `<producer-dir>` (using `PY=python3`):

```bash
# 1. Verify SHA-256 of the new certificate
shasum -a 256 certs/C47-upper-new.json
# Expected: a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e

# 2. Verifier #1: unmodified Kir2026 Arb checker (~33s)
$PY refs/kir2026/c47-upper/verify/verify_arb.py certs/C47-upper-new.json

# 3. Verifier #2: unmodified Kir2026 mpmath.iv checker (~172s)
$PY refs/kir2026/c47-upper/verify/verify_mpmath.py certs/C47-upper-new.json

# 4. Verifier #3: separately written independent mpmath.iv verifier (~20 min on 4 workers)
$PY verify/verify_independent.py certs/C47-upper-new.json --workers 4

# 5. Direct 63-digit quadrature spot checks (9 points, ~195s)
$PY refs/kir2026/c47-upper/verify/spot_checks.py certs/C47-upper-new.json

# 6. Negative controls (8/8 rejected by both verify_arb.py and verify_independent.py)
$PY verify/run_controls.py certs/C47-upper-new.json
```

## Sources & Prior Art Recheck

See [PRIOR_ART.md](PRIOR_ART.md) for full links and provenance. Final recheck on 2026-12-01 01:02 EST:
- `teorth/optimizationproblems` `constants/47a.md` (blob SHA `dd1a215bf476b4bfc0a5e4a5c0aacd96554abd6e`): best upper bound remains `[Kir2026]` $3.590869^*$; zero open PRs touching `47a` / `C47`.
- `willk30/optimization-certificates` (`c47-upper`): latest commit remains `c1ead4cfdde623a57d3a60f8b8abe56337095927` (2026-11-27).
- `tejasvi/square-maximal-weak-type`: pinned commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a` (2026-10-28).

## Limitations & Next Steps

- **Limitations**: We certified at uniform spacing $h = 1/32$ with $\alpha = 47/40$, $R = 33/20$. Our two-level $h_c = 1/32, h = 1/64$ LP (`task-400`) stalled in HiGHS dual simplex on `it 1`, so finer-$h$ gains remain untapped.
- **Next steps**:
  1. Run two-level $h_c = 1/32, h = 1/64$ (with fine bands around $r = 1$ and $r = R$) using pure IPM or a multi-threaded barrier solver (e.g., Clarabel / Gurobi / HiGHS IPM on every iteration) — preliminary `h=1/16 -> 1/24 -> 1/32` scaling suggests $h = 1/64$ could push $C_{47}$ below $3.588$.
  2. Explore adding a second radial term or optimizing a mixed-direction generator (as noted in [Kir2026] `PROOF.md`).

## Referee Rubric

- `CONTROLS:` No assumption overrode the controls. Both positive baselines ([Kir2026] `replay.sh` `REPLAY PASS` with `3.59086883149213462394...` and `verify/verify_independent.py` `ACCEPT` across 116,514 C4 boxes; [Lin2026] exact `2787954611/718800000 < 3.879`) and all 8/8 negative controls in `verify/run_controls.py certs/C47-upper-new.json` (`NC1`–`NC8`) behaved exactly as required, with both `verify_arb.py` and `verify_independent.py` rejecting every corrupted certificate (including identical rejected boxes on `NC5` and `NC6`).
- `CONTRADICTING:` No contradicting data was dropped or ignored. Failed experiments — including the $R = 42/25$ $h = 1/32$ run (`task-365`, $3.591358 > 3.590869$), the stalled two-level $h = 1/64$ run (`task-400`), the uncertified Run 1b candidate with the $-0.073$ valley in cell `(7, 5)` (`task-419`), and the infeasible Run 1c (`task-491`) — are explicitly reported above. Every box of the continuum domain $[0, \max(n+2, \lceil R/h\rceil)]^2 \cap \{v \le u\}$ was exhaustively covered by all three verifiers (`33,248`, `41,877`, and `160,742` C4 boxes, 0 unresolved).
- `LABELS:` No external label or annotation was trusted without checking against raw data. The live `constants/47a.md` table, open PR list, and `willk30/optimization-certificates` commit history were fetched directly via `gh api` at start and end of the job; [Kir2026]'s `C47-upper.json` SHA-256 and full proof were replayed locally (`replay.sh`); and the analytic generator formula was cross-checked directly against the defining second-difference integral at 9 points via 63-digit quadrature (`spot_checks.py`, max discrepancy `2.54e-57`).
