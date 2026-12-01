# Referee 6 report: C68 >= 4519/10000 (Korenblum's constant), interval-only clean-room check

Referee: Claude (cross-family; producer gemini-4-neon-medium), 2026-12-01, job `math_wave_1030/c68_referee6/`.
Certificate: `cert/record_0.4519.json`, copied from `../c68_r4/certificates/`. SHA-256
`bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050`, re-hashed and matching.
Theorem: `ext/kir2026/c68-korenblum-lower/PROOF.md` from my own clone of willk30/optimization-certificates at
`b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`; `shasum -c SHA256SUMS` all OK.
Clean room: I did not import, run or copy any code from `../c68_r4` or `../c68_referee5`. I read only
`../c68_referee5/REFEREE.md`. I read `verify_mpfr.c` l.492-1443 to see the MJ search region and did not copy it.
All checker code is in `src/`: `core.py`, `part_a.py`, `mj.py`, `upper.py`, `run_mj.py` and `make_perturbed.py`.

**Arithmetic.** python-flint `arb` at 256 bits handles every transcendental quantity. Everything else is exact:
`Fraction`/`fmpq`, Python ints, and integer-only numpy (`int64`) arrays inside the branch-and-bound. Arb ball
endpoints are turned into integer fixed-point values with directed rounding (`floor(2^s * lower)` and
`ceil(2^s * upper)`). `lint_float.py` scans `src/*.py` with `tokenize` for float literals, `float`, `math`,
float clocks and float dtypes. Result: `LINT: CLEAN` (see section (d)).

## (a) Structure, moments, tails, tau_0 (`src/part_a.py`, arb 256 + Fraction)

Command: `~/dev/open-science/.venv/bin/python -I src/part_a.py cert/record_0.4519.json` (0.3 s CPU, log `logs/final/part_a_record_0.4519.log`). All 25 checks PASS:
- Structure (exact): mode `minkowski_jensen`; c = 4519/10000 lies in [1/4, 1); c^2 < R = 999/1000 < R1 < R2 < 1; t_1 = c^2 = 20421361/10^8; t is strictly increasing; t_16 = R; w > 0; eta, delta >= 0; eta_1 = delta_1 = 0; delta = 0 <=> eta = 0; N = 3; K1, K2 >= 1. The extra JSON keys `mj_grid` and `name` are not used by my checker.
- tilde-tau_j^2 (bonus atoms 1-5): 0.986795649, 0.994336959, 0.994545210, 0.997742356, 0.999015111, all in (0, 1). 1/tau0^2 - eta > 1 for each.
- Tail slope, Lemma 6.2(1): bound 0.0316979292 >= K_tail = 0.0316947594.
- M0 (exact): sum w = 0.989661874 <= R. sum w(1+delta) - R = +2.309e-6.
- M1, all 1 <= k < 17515: min rel margin +1.760e-6 at k = 8512. K1 tail w_16 (K1+1)/R = 1.0000867.
- M2, all 1 <= k < 27333: min rel margin +8.624e-7 at k = 5027. K2 tail ratio 5.759e-5 < 1.

These agree with referee 5's arb/MPFR numbers. My M2 margin is slightly smaller (8.624e-7 vs 8.632e-7) because I use the
tilde-tau^2 of R0' (next paragraph) for every atom, which is conservative.

**R0' convention.** For each atom I take R0' := the upper endpoint of the arb ball for R0^{(N)}(sqrt t), an exact dyadic >= R0.
I then use tau0' = tanh(R0'/2) and tilde-tau'^2 = (tau0'^-2 - eta)^-1, and the same values in M2 (upper end) and in MJ (lower end).
Theorem 5.2 stays valid with R0' >= R0. Its proof of (1) only needs Delta + eta > 0, and Delta >= 0 still holds since h <= R <= R0 <= R0'.
Its proof of (2) only needs R <= R0'. The search region gets larger, and M2 gets harder.

## (b) Minkowski-Jensen infima, own interval branch-and-bound (`src/mj.py`)

**Region (PROOF.md Thm 5.2(2)).** For R in (0, R0'] the flat cap applies. For R <= R_floor it alone gives
log(2/(cosh R_floor - 1) - K0 + eta) > log target, where K0 = 2/(cosh R0' - 1) and R_floor is a dyadic about 1.0 below R0'.
On [R_floor, R0'] the B&B covers two cases:
- m = 2: boxes in (R, alpha2), with alpha2 in [0, pi] and the constraint cosh D(pi - alpha2) >= cosh 2R.
- m = 3: boxes in (R, p2, p3, alpha2, alpha3). The weight polygon is p3 <= p2 <= p1 = 1 - p2 - p3 <= 1/2 (outward-rounded clipping).
  alpha2 is in [0, pi] and alpha3 in [-pi, pi]. The three arc constraints cosh D(phi_ij) >= 1 + sinh^2 R * (...) give
  phi_ij lower bounds that clip alpha2 and alpha3 and prune when the bounds sum past 2 pi or dist(alpha2, alpha3) cannot reach phi_23.
- In both cases the integrand bound is cosh h <= min(cosh R, sum p_i F(dist(theta, theta_i)) / cosh R) with F = cosh D_A^{(N)}(r; .).

**Rigour per box.**
- F is increasing on [0, pi]. Lemma 3.1(3) covers g_A; for the partial sum I re-checked the Lemma 4.1 pairing argument: pairs (n, -n-1) decrease and the n = +N term decreases.
  So F(phi) <= F_hi[k] for phi <= k pi/M. The table F_hi[k] holds arb upper ends at the 2^12 grid points, made monotone by a running max.
- Each theta-bin uses the maximal distance to each contact arc, computed in exact integers as min(pi, center distance + half-widths).
- The weights take the vertex of the p-box that maximises the linear form.
- S/cosh R is bounded on a geometric grid rho^n (rho = 1 + 2^-16; integer recurrence rounded down), and cosh R_a >= rho^jR.
- G(H) = log(max(0, 2/(H-1) - K0) + eta) is decreasing; it is tabulated as floor(2^32 G(rho^n)) from arb lower ends.
- The box lower bound is the bin average, compared in exact integers against ceil(2^32 * nbins * log target).
- Refinement is adaptive. It chooses between theta-bin halving (to 4096 bins) and bisection of the widest useful parameter, picking the split with the best worst-child bound.

**Result.** Command: `python -I src/run_mj.py cert/record_0.4519.json J 12 1/2 results/final/mj_atomJ.json` for J = 1..5.
Each atom ran in 19-25 s with peak RSS 72-90 MB (`/usr/bin/time -l`, `logs/final/`). All five are CERTIFIED:

| atom | t | tilde-tau^2 | needed C_MJ > delta/tilde-tau^2 | certified C_MJ >= | certified delta_max = tilde-tau^2 C | cert delta | abs margin | m=2 / m=3 evals |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.609906 | 0.98679565 | 0.0236453522 | 0.0236456106 | 0.0233333856 | 0.0233331307 | 2.55e-7 | 51 / 40433 |
| 2 | 0.832651 | 0.99433696 | 0.0099184962 | 0.0099191165 | 0.0098629441 | 0.0098623274 | 6.17e-7 | 51 / 48331 |
| 3 | 0.838539 | 0.99454521 | 0.0095479498 | 0.0095483012 | 0.0094962172 | 0.0094958678 | 3.49e-7 | 51 / 48518 |
| 4 | 0.930957 | 0.99774236 | 0.0039151521 | 0.0039151564 | 0.0039063174 | 0.0039063131 | 4.26e-9 | 51 / 52995 |
| 5 | 0.969373 | 0.99901511 | 0.0017016868 | 0.0017017448 | 0.0017000687 | 0.0017000109 | 5.79e-8 | 51 / 54612 |

The B&B stops refining as soon as every box clears the target. So "certified C_MJ >=" is the bound I proved, not an estimate of the infimum.
Upper bounds from explicit admissible configurations (m = 2, antipodal contacts, R <= R0, outward-rounded the other way; `src/upper.py`, `results/mj_upper.json`)
put tilde-tau^2 C_MJ at most 0.0464, 0.0184, 0.0177, 0.00713 and 0.00308. These are 1.8-2.0x the certificate's delta, so the true infimum lies in between.
Raising the bar to delta x 1.25 or x 1.5: m = 2 still certifies, but m = 3 did not certify within 10 min. The worst open box stays about 0.09 above the original log target (`results/sweep_*.json`).
So the certified headroom is small, but it is rigorous and positive for every atom. Referee 5's atom-5 stall does not recur: the m = 3 weight-polygon clipping and the exact arc-constraint pruning close it in 25 s.

## (c) Controls

| control | file | my checker | reason |
|---|---|---|---|
| positive: candidate | `cert/record_0.4519.json` | PASS (a) + (b) | above |
| raise c to 4520/10000, t_1 = new c^2 | `perturbed/p1_raise_c_4520.json` | FAIL | tail slope 0.03165192 < K_tail; M2 rel -8.34e-5 at k = 1 |
| raise c, keep t_1 | `perturbed/p1b_raise_c_keep_t1.json` | FAIL | t_1 != c^2; tail slope; M2 |
| lower atom-2 weight 1% | `perturbed/p2_w2_minus_1pct.json` | FAIL | M0b excess -4.55e-4; M1 rel -9.43e-4 at k = 2 |
| lower atom-12 weight 0.1% (M0 still passes) | `perturbed/p2b_w12_minus_0p1pct.json` | FAIL | M1 rel -3.62e-4 at k = 1566 |
| raise delta_1 to 0.0464768466 (> 1.001 x the explicit-config upper bound of tilde-tau^2 C_MJ) | `results/final/negctl_atom1.json` | NOT CERTIFIED (5-min cap) | provably invalid: no sound checker can certify it |
| raise delta_5 to 0.00308162622 (same construction) | `results/final/negctl_atom5.json` | NOT CERTIFIED (m = 2 stuck at minimal box) | provably invalid |

The part-(a) logs are `logs/final/part_a_*.log`. The two delta controls use a value proven to exceed tilde-tau^2 C_MJ by an explicit configuration, so the rejection is correct and not just a timeout on a valid input.

## (d) Lint and reproduction

`python3 lint_float.py` -> `LINT: CLEAN`. It checks `src/*.py` for float literals, `float`, `math`, float clocks and float dtypes.
To reproduce: `shasum -a 256 cert/record_0.4519.json`, then `python -I src/part_a.py cert/record_0.4519.json`, then
`python -I src/run_mj.py cert/record_0.4519.json J 12 1/2 out.json` for J = 1..5 (about 2 min in total on one core), then `python -I src/make_perturbed.py` and part_a on `perturbed/*.json`.
For the delta controls: `python -I src/run_upper.py` followed by the run_mj lines in `logs/final/jobs.txt`. Use the shared venv `~/dev/open-science/.venv/bin/python` throughout.

## Rubric
- CONTROLS: The positive control passes (a) and all five MJ atoms (`results/final/mj_atom*.json`, `certified: true`). Seven negative controls are all rejected (table (c)).
  Two of them change delta to a value proven invalid by an explicit configuration (`results/mj_upper.json`). No assumption overrode what the controls show.
  The one modelling choice, R0' >= R0, is argued above. It makes M2 strictly harder, and M2 still passes at +8.624e-7.
- CONTRADICTING: Nothing was dropped. The thin margins are listed: MJ abs delta margins 4.26e-9 to 6.17e-7, by construction of a stop-at-target B&B. M2 is +8.624e-7 (k = 5027), M0b +2.31e-6, and the K1 tail 1.0000867.
  The failed x1.25/x1.5 sweeps are reported, not hidden (`results/sweep_*.json`, all `certified: false` on m = 3 within 10 min). They do not contradict the claim, which needs only x1.
- LABELS: I did not trust the producer's or Kirschenman's PASS labels. I re-hashed the certificate, re-cloned the theorem at the pinned commit and verified SHA256SUMS.
  I recomputed tau_0, the moments and the MJ infima in my own code. Every bonus-atom tilde-tau^2 comes from my own R0 (log `logs/final/part_a_record_0.4519.log`).

## Caveats
1. The analytic theorem is Kirschenman's unrefereed PROOF.md (asterisk on 0.4505* in the live table, per referee 5's 2026-11-30 check). Like referee 5, I did not re-derive Theorem 3.3 or the numeric constants of Lemma 4.1.
   I did re-check the steps (b) relies on: Lemma 5.1, Thm 5.2(1)-(2) and the partial-sum monotonicity of F. The candidate inherits exactly the 0.4505* status.
2. Is this new? Relative to the live table as checked by referee 5 on 2026-11-30, yes: 0.4519 > 0.4505*. I did not re-check the table, open PRs or arXiv in this job.
3. The MJ checks were run with a 2^12-point F table and up to 4096 theta-bins. This is rigorous at any resolution, but it leaves the certified headroom close to the certificate's delta (abs margin down to 4.3e-9 on atom 4).

Caveat 1 of referee 5 (MJ infima checked by only one code) is closed: the five infima are now certified by a second, independent interval code.

VERDICT: HOLDS WITH CAVEATS
