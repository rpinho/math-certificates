RESULT: yes
Shipped: Certified lower bound C_68 >= 4519/10000 = 0.4519 (+0.0014 strictly above [Kir2026]'s 901/2000 = 0.4505) via exact rational certificate certificates/record_0.4519.json, independently verified by two zero-code-sharing 320-bit interval checkers ([Kir2026]'s unmodified C99/GMP/MPFR-320 verify_mpfr and separately written Python/flint Arb-320 verify_arb320.py) plus 12/12 rejected negative controls.
NEW: yes

# Certified Improvement for Korenblum's Constant: $C_{68} \ge \frac{4519}{10000} = 0.4519$

## 1. Headline Result and Verification Status

- **Exact rational bound:** $c = \frac{4519}{10000} = 0.4519$ (beats `[Kir2026]`'s current table record $\frac{901}{2000} = 0.4505^{*}$ by $+\frac{7}{5000} = +0.0014$).
- **Certificate file:** `certificates/record_0.4519.json`
  - SHA-256: `bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050`
  - Structure: 16 exact rational atoms on $[c^2, R]$ with $R = 999/1000$, $R_1 = 4999/5000$, $R_2 = 9999/10000$, $K_{\mathrm{tail}} = 3169475943/10^{11}$, $K_1 = 17{,}515$, $K_2 = 27{,}333$, $N_{\mathrm{green}} = 3$, 5 Case-2 Minkowski–Jensen $p_0$-bonus interior atoms, `mj_grid = {n_R: 80, n_th: 500, n_sub: 6, dR_max: "7/5"}`.
  - Exact measure masses: $\mu([c^2, 1]) = \sum w_j + (1 - R) \approx 0.99066187 < 1$; Case-2 zeroth moment $\sum w_j(1 + \delta_j) + (1 - R) \approx 1.00000231 > 1$.
- **Analytic basis:** Uses `[Kir2026]`'s exact annulus Green's-function Möbius pseudodistance + hyperbolic Kirszbraun + Case-2 Minkowski–Jensen $p_0$-bonus + unified moment-duality framework (`kir2026_repo/c68-korenblum-lower/PROOF.md`, pinned commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`) with **zero new unproved analytic lemmas**.
- **What unlocked the +0.0014 gain:**
  1. Expanding the atomic measure from `[Kir2026]`'s aggressively merged 12 atoms (`merge_gap=0.12`) to 16–18 locally coordinate-refined atoms (`merge_gap=0.03`) and tightening $\eta_{\mathrm{mult}}$ from $10^{-4}$ to $10^{-5}$.
  2. Discovering that `[Kir2026]`'s coarse Minkowski–Jensen quadrature grid `(n_R=28, n_th=96, n_sub=6)` sacrificed ~25% of the certified $p_0$-bonus (`delta / (1 - tau0^2) = 1.436` vs `1.806` at `(80, 500, 6)`), driven primarily by linear-cost `n_th` and `n_R` rather than quadratic-cost `n_sub`.
  3. Operating strictly within `[Kir2026]`'s unmodified `verify_mpfr.c` buffer limits (`n_th <= 508`, `n_R <= 240`, `MAX_ATOMS = 64`), so `[Kir2026]`'s own unmodified C/MPFR-320 verifier certifies the new record out of the box.

### Dual Verification Summary

| Certificate | Bound $c$ | Atoms (Bonus) | $K_1$ | $K_2$ | Min Rel. M1 Margin | Min Rel. M2 Margin | $K_2$ Tail Ratio | Unmodified MPFR-320 (`verify_mpfr`) | Independent Arb-320 (`verify_arb320.py`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `cal_wikstrom_0.4263` | $4263/10000$ | 15 (0) | 18,941 | 27,503 | $+3.747\times 10^{-5}$ ($k=371$) | $+3.661\times 10^{-5}$ ($k=5307$) | $5.366\times 10^{-5}$ | PASS (0.27s) | PASS (1.12s) |
| `cal_pinho_0.432` | $54/125$ | 12 (0) | 31,279 | 24,000 | $+2.096\times 10^{-6}$ ($k=5714$) | $+2.285\times 10^{-7}$ ($k=8502$) | $1.220\times 10^{-3}$ | PASS (0.36s) | PASS (0.87s) |
| `cal_kirszbraun_0.446` | $223/500$ | 19 (0) | 17,376 | 27,227 | $+1.588\times 10^{-6}$ ($k=8471$) | $+2.084\times 10^{-6}$ ($k=5057$) | $5.815\times 10^{-5}$ | PASS (0.43s) | PASS (1.23s) |
| `record_0.4505` (`[Kir2026]`) | $901/2000$ | 12 (5) | 14,510 | 27,308 | $+1.174\times 10^{-5}$ ($k=6734$) | $+1.174\times 10^{-5}$ ($k=1103$) | $6.867\times 10^{-5}$ | PASS (86.74s) | PASS (419.64s) |
| `cand_0.4517_R0.9990_g60_384` | $4517/10000$ | 18 (5) | 16,067 | 27,330 | $+4.038\times 10^{-6}$ ($k=7512$) | $+8.504\times 10^{-6}$ ($k=2377$) | $6.232\times 10^{-5}$ | PASS (489.88s, 4.2 MB RSS) | PASS (1344.60s, 38.3 MB RSS) |
| **`record_0.4519` (New Record)** | **$4519/10000$** | **16 (5)** | **17,515** | **27,333** | **$+1.760\times 10^{-6}$ ($k=8512$)** | **$+8.632\times 10^{-7}$ ($k=5027$)** | **$5.759\times 10^{-5}$** | **PASS (968.51s, 4.3 MB RSS, `min_delta_margin=+5.516e-06`)** | **PASS (1274.76s, 38.6 MB RSS)** |

Note: `[Kir2026]`'s unmodified `verify_arb.py` (256-bit Arb) also passed all 4 historical/baseline certificates during `./replay.sh` (140.46s on `record_0.4505`, 12/12 negative controls, `SHA256SUMS` OK).

## 2. Exact Reproduction Commands

All commands run from `.` (the producer job directory):

```bash
# 1. Baseline reproduction of [Kir2026] (0.4263, 0.432, 0.446, 0.4505 + 12 negative controls)
cd kir2026_repo/c68-korenblum-lower && PYTHON_BIN=../../.venv/bin/python nice -n 10 ./replay.sh
cd ../..

# 2. Verify the new c = 4519/10000 = 0.4519 record with [Kir2026]'s unmodified C99/GMP/MPFR-320 checker
nice -n 10 ./kir2026_repo/c68-korenblum-lower/verify_mpfr certificates/record_0.4519.json

# 3. Verify the new c = 4519/10000 = 0.4519 record with our separately written Python/flint Arb-320 checker
VERIFY_WORKERS=5 nice -n 10 ../../.venv/bin/python verify_arb320.py certificates/record_0.4519.json

# 4. Run the 12-case negative-control suite on record_0.4519.json (both checkers must reject 12/12)
nice -n 10 ../../.venv/bin/python run_controls_r4.py certificates/record_0.4519.json
```

## 3. Prior Art, Credits, and Novelty Check

See `PRIOR_ART.md` for full links and dates.
- **Scoreboard checked (2026-11-30):** `teorth/optimizationproblems` `constants/68a.md` (latest commit `ad8918c24b3e391115fbddeeda46956b235a3b99`, 2026-11-29; no open PRs touching `68a`). Current recorded lower bound: $901/2000 = 0.4505^{*}$ (`[Kir2026]`).
- **Code checked (2026-11-30):** `willk30/optimization-certificates` `c68-korenblum-lower` (latest commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`, 2026-11-27).
- **Credits:** This result builds directly on Will Kirschenman's `[Kir2026]` annulus Kirszbraun + Minkowski–Jensen $p_0$-bonus theorem and unmodified MPFR-320 verifier, as well as the preceding chain of work by Chunjie Wang (`[Wang2025]`), Frank Wikström (`[Wik2026]`, moment duality), Ricardo Pinho (`[Pin2026]`, `[Pin2026b]`), and V. Patankar (`[Pat2026]`).

## 4. Failed Experiments, Limitations, and Next Steps

- **Statistical holdout note:** This is an exact mathematical certificate task (verified universally over all $k \ge 1$ and all contact configurations via 320-bit interval arithmetic); no statistical train/test holdout applies.
- **Unrefereed analytic dependency:** The quantitative inequalities in `certificates/record_0.4519.json` are machine-checked by two zero-code-sharing 320-bit interval checkers, while the underlying analytic proof (`[Kir2026]` `PROOF.md`) remains unrefereed mathematics (same verification boundary as `[Kir2026]`).
- **Failed / saturated directions:**
  - Pushing $R$ from $999/1000$ to $9995/10000$ increased the LP ceiling by $< 10^{-6}$ while doubling $K_1, K_2$, so $R = 999/1000$ was retained.
  - Increasing $\eta_{\mathrm{mult}}$ above $10^{-4}$ (tested up to $0.8$) was strictly dominated in the multi-$\eta$ LP by tiny $\eta_{\mathrm{mult}} \in \{10^{-5}, 10^{-4}\}$.
  - A float64-feasible candidate for $c = 113/250 = 0.4520$ was found at `mj_grid = (100, 768, 6)` (`certificates/record_0.4520_g100_768_b6.json`), but `[Kir2026]`'s unmodified `verify_mpfr.c` uses a fixed stack buffer `long u_raw[512]` (line 968) that segfaults when `n_th > 508`. We stayed strictly inside `n_th <= 508` (`n_th = 500`) so `[Kir2026]`'s unmodified verifier certifies `4519/10000 = 0.4519`.
  - Contact-row correction (`../c68r3`) was skipped per Step 2(c) because pure atom + grid optimization already exceeded $0.4505 + 10^{-4}$ by 14x (`+0.0014`).
- **Next steps:** Dynamically allocating `u_raw` in a C/MPFR verifier (or writing a fresh C/MPFR-384 verifier with larger `tab_n`) would immediately allow certifying $c = 113/250 = 0.4520$ (`grid=(100, 768, 6)`) and exploring up to $\approx 0.4523$ (`grid=(160, 1536, 6)`).

## 5. Referee Rubric

- `CONTROLS:` No assumption overrode the controls. Positive controls reproduced all 4 historical benchmarks (`0.4263`, `0.432`, `0.446`, `0.4505`) identically on both `[Kir2026]`'s unmodified `verify_mpfr` and our separately written `verify_arb320.py` (`replay.sh` and `verify_arb320.py` outputs). All 12/12 tampered negative controls in `negative_controls/neg01..neg12.json` (run via `run_controls_r4.py certificates/record_0.4519.json`, covering inflated $c$, overstated $K_{\mathrm{tail}}$, inflated $\delta_1$, M0 deficit, M0 mass overflow, exact-mode $\sum w_j \ne R$, broken $K_1$ and $K_2$ tails, negative weight, boundary bonus, mode mismatch, and M1 violation) were rejected by both checkers.
- `CONTRADICTING:` No contradicting data was dropped or ignored. The `verify_mpfr` segfault (exit 139) on `n_th = 768` (`record_0.4520_g100_768_b6.json`, traced to `long u_raw[512]` at `kir2026_repo/c68-korenblum-lower/verify_mpfr.c:968`), the LP failures at `c = 0.4520` (`n_th = 500`, margin `-7.71e-7`) and `c = 0.4518` (`grid=(60,384,6)`, `M0=0.99999783`), and the ~1.83% conservative gap between float64 `rigorous_C_v3` and MPFR-320 `verify_mpfr` (observed via `min_delta_margin=+6.536e-06` on `cand_0.4517_R0.9990_g60_384.json` at `safety=0.980`) are all explicitly reported above.
- `LABELS:` No external label or cached pass was trusted without checking raw data. Both `verify_mpfr` and `verify_arb320.py` parse exact rational strings directly from `certificates/record_0.4519.json`, recompute $K_{\mathrm{tail}}$, every $\tau_0^{(N)}(t_j)^2$, all 5 Minkowski–Jensen 4D contact-configuration infima, all $K_1 - 1 = 17{,}514$ first moments, all $K_2 - 1 = 27{,}332$ second moments, and both analytic tails from scratch in 320-bit interval arithmetic.
