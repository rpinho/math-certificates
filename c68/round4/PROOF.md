# Proof Basis and Scope (C68 Round 4)

## Analytic theorem (unchanged, unrefereed)

This round introduces **no new analytic lemma**. Every analytic step is taken verbatim from Will Kirschenman's `[Kir2026]` proof document at pinned commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b` of [Kirschenman's repository](https://github.com/willk30/optimization-certificates/blob/b3346b5b39db17316d0fc4bc799b99a8bc1ef86b/c68-korenblum-lower/PROOF.md):

1. **Theorem 3.3 (annulus Green's-function Möbius pseudodistance):** strict upper bound $d_A(r; \theta) < d_A^{(N)}(r; \theta)$ via the covering-strip Green's function and integer flux condition, for any $N \ge 1$.
2. **Lemma 4.1 and Theorem 4.2 (hyperbolic Kirszbraun):** enclosing hyperbolic disk radius $R \le R_0^{(N)}(r) = \frac{1}{2} D_A^{(N)}(r; \pi)$ and contraction ratio $\tau_0^{(N)}(t)^2$.
3. **Theorem 5.2 (Case-2 Minkowski–Jensen $p_0$-bonus):** when $g(0) = 0$ and $p_0 > 0$, for any $\eta > 0$ with $\tilde{\tau}^2 = ((\tau_0^{(N)})^{-2} - \eta)^{-1} \in (0, 1)$, $P(t) + \delta p_0 \le \tilde{\tau}^2 Q(t)$ holds whenever $\delta \le \tilde{\tau}^2 C_{\mathrm{MJ}}(c, \sqrt{t}, \eta)$.
4. **Theorem 6.1 and Lemma 6.2 (unified moment duality and elementary analytic tails):** conditions $(M_0)$, $(M_1)$ for all $k \ge 1$ (finite check $k < K_1$ plus tail $w_m (K_1 + 1) \ge R$), $(M_2)$ for all $k \ge 1$ (finite check $k < K_2$ plus tail on $[R, R_1, R_2, 1]$), and the tail slope bound $1 - \tau_0^{(N)}(t)^2 \ge K_{\mathrm{tail}}(1 - t)$ on $[R, 1)$.

`[Kir2026]`'s proof is unrefereed mathematics and is not mechanically formalized. This round inherits that exact verification boundary; the asterisk remains.

## What this round changes

This round refines only the finite rational certificate [certificates/record_0.4519.json](certificates/record_0.4519.json) (SHA-256 `bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050`), keeping all hypotheses of Theorem 6.1 and Lemma 6.2 intact:

- **Bound:** $c = 4519/10000 = 0.4519$ (rigorous, `verify_arb320.py`), up from $901/2000 = 0.4505$.
- **Atomic measure:** 16 exact rational atoms on $[c^2, R]$ with $R = 999/1000$, $R_1 = 4999/5000$, $R_2 = 9999/10000$, $K_{\mathrm{tail}} = 3169475943/100000000000$, $K_1 = 17515$, $K_2 = 27333$, and $N_{\mathrm{green}} = 3$ (rigorous, `verify_arb320.py`).
- **Minkowski–Jensen grid and $\eta$:** 5 interior bonus atoms with search multiplier $\eta_{\mathrm{mult}} = 10^{-5}$ (stored as exact rational absolute values $\eta_j$ in the JSON) and verifier partition grid `mj_grid = {n_R: 80, n_th: 500, n_sub: 6, dR_max: "7/5"}` (rigorous, `verify_arb320.py`).

As audited in [referee/earlier/REFEREE.md](referee/earlier/REFEREE.md), `mj_grid` is a verifier-internal partition parameter for outward-rounded lower bounds on $C_{\mathrm{MJ}}$ and stays strictly inside the fixed buffer bounds of Kirschenman's unmodified [C verifier source](https://github.com/willk30/optimization-certificates/blob/b3346b5b39db17316d0fc4bc799b99a8bc1ef86b/c68-korenblum-lower/verify_mpfr.c) (`n_th = 500`, `n_R = 80`, `16` atoms).

## Quantitative verification

All finite inequalities, tails, tail slope, and Minkowski–Jensen infima in [certificates/record_0.4519.json](certificates/record_0.4519.json) are checked in 320-bit interval arithmetic by [verify_arb320.py](verify_arb320.py) and by Kirschenman's unmodified `verify_mpfr`, and in 256-bit interval arithmetic by the clean-room AI referee 6's own checker ([referee/src/part_a.py](referee/src/part_a.py) and [referee/src/run_mj.py](referee/src/run_mj.py); see [referee/README.md](referee/README.md)).
