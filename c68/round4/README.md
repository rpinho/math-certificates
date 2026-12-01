# C68 (Korenblum's constant) — Round 4 Certificate

Korenblum's constant C68 is the largest radius kappa strictly between zero and one such that whenever analytic functions f and g on the unit disk satisfy |f(z)| bounded above by |g(z)| on the outer annulus between radius kappa and the unit circle, their Bergman A2 norms satisfy ||f||_2 bounded above by ||g||_2.

The candidate lower bound is **C68 >= 4519/10000 = 0.4519** (rigorous 320-bit interval arithmetic, `verify_arb320.py`).

Exact margins over prior rows on the Korenblum constant page (rigorous exact subtraction, `comparison.py`):

- **0.0014** (`7/5000`) above Will Kirschenman's `[Kir2026]` table record `901/2000` (`0.4505`).
- **0.0049** (`49/10000`) above Ricardo Pinho's `[Pin2026b]` row `0.447`.
- **0.0199** (`199/10000`) above Ricardo Pinho's `[Pin2026]` row `0.432`.
- **0.0059** (`59/10000`) above V. Patankar's `[Pat2026]` row `0.446`.
- **0.0256** (`16/625`) above Frank Wikström's `[Wik2026]` unasterisked bound `0.4263`.

## Summary of the certificate

This round adds no new analytic lemma. The theorem is Will Kirschenman's `[Kir2026]` annulus Green's-function Möbius pseudodistance, hyperbolic Kirszbraun, Case-2 Minkowski–Jensen p_0-bonus, and unified moment-duality framework, unchanged and unrefereed (see [PROOF.md](PROOF.md)).

The certificate [certificates/record_0.4519.json](certificates/record_0.4519.json) (SHA-256 `bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050`) refines Kirschenman's construction within his unmodified `verify_mpfr` buffer limits:

- 16 exact rational atoms on $[c^2, R]$ with `R = 999/1000`, `R1 = 4999/5000`, `R2 = 9999/10000`, `K_tail = 3169475943/100000000000`, `K1 = 17515`, `K2 = 27333`, and `N_green = 3` (rigorous parameters, `verify_arb320.py`).
- 5 interior atoms carry a Case-2 Minkowski–Jensen p_0-bonus, evaluated on `mj_grid = (80, 500, 6)` with `dR_max = 7/5` and search multiplier `1e-5` (rigorous parameters, `verify_arb320.py`).

## Verification and caveats

- **Kirschenman's unmodified `verify_mpfr` (C99/GMP/MPFR-320):** built from commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b` of [Kirschenman's repository](https://github.com/willk30/optimization-certificates/tree/b3346b5b39db17316d0fc4bc799b99a8bc1ef86b/c68-korenblum-lower) (external source, not shipped here). Passes [certificates/record_0.4519.json](certificates/record_0.4519.json) with identical moment margins.
- **Separately written Arb-320 checker ([verify_arb320.py](verify_arb320.py)):** 320-bit `python-flint` ball arithmetic. Passes [certificates/record_0.4519.json](certificates/record_0.4519.json).
- **Negative controls ([run_controls_r4.py](run_controls_r4.py)):** 12 tampered certificates rejected by both `verify_arb320.py` and Kirschenman's `verify_mpfr`.
- **Clean-room AI referees ([referee/README.md](referee/README.md), [referee/REFEREE.md](referee/REFEREE.md)):** Two clean-room AI referees on a different model family (Claude) from the producer (Gemini 4 Neon), both returning `HOLDS WITH CAVEATS`. Referee 6's own interval-only checker ([referee/src/part_a.py](referee/src/part_a.py), [referee/src/run_mj.py](referee/src/run_mj.py)) verified structure, zeroth, first, and second moments, both tails, the tail slope, `tau_0`, and all five Minkowski–Jensen infima, closing referee 5's caveat on the Minkowski–Jensen step (referee 5's report and logs are preserved in [referee/earlier/](referee/earlier/)). The underlying theorem in `[Kir2026]` remains unrefereed.

## Contents

- [PROOF.md](PROOF.md) — analytic basis and scope of this round
- [CREDITS.md](CREDITS.md) — attribution chain
- [PRIOR_ART.md](PRIOR_ART.md) — scoreboard and baseline check
- [REPRODUCE.md](REPRODUCE.md) — exact reproduction commands
- [certificates/record_0.4519.json](certificates/record_0.4519.json) — exact rational certificate
- [verify_arb320.py](verify_arb320.py) — 320-bit Arb ball-arithmetic checker
- [run_controls_r4.py](run_controls_r4.py) — 12-case negative-control harness
- [comparison.py](comparison.py) — exact rational margin check
- [referee/](referee/README.md) — clean-room AI referee 6 report, interval-only checker, results, and logs, plus referee 5 record in [referee/earlier/](referee/earlier/)
- [release_validation/](release_validation/) — replay logs and timing outputs from the release copy
