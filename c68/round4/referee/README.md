# Clean-Room AI Referee Record (C68 Round 4)

- **Referees:** Two clean-room AI referees on a different model family (Claude) from the producer (Gemini 4 Neon). Both returned `VERDICT: HOLDS WITH CAVEATS`.
- **Current clean-room replay (referee 6):** [REFEREE.md](REFEREE.md), interval-only checker in [src/](src/), outputs in [results/](results/), and run logs in [logs/](logs/), copied byte for byte.
- **Earlier clean-room pass (referee 5):** [earlier/REFEREE.md](earlier/REFEREE.md) and [earlier/logs/](earlier/logs/) preserved for the record (its float-containing script is not in the replay path).
- **Clean-room boundary:** Neither referee read, imported, copied, or ran producer code. Referee 6 read only the certificate ([certificates/record_0.4519.json](../certificates/record_0.4519.json)), referee 5's report, and Will Kirschenman's `[Kir2026]` proof document (cloned separately at pinned commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`; it also read Kirschenman's [C verifier source](https://github.com/willk30/optimization-certificates/blob/b3346b5b39db17316d0fc4bc799b99a8bc1ef86b/c68-korenblum-lower/verify_mpfr.c) lines 492–1443 for the search region without copying it). Referee 5 read the certificate, [sources/producer-report.md](sources/producer-report.md), the live [Korenblum constant page](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/68a.md), and `[Kir2026]`'s proof document.
- **Relativised paths:** In [sources/producer-report.md](sources/producer-report.md), local home paths were replaced with paths relative to the producer job directory; all other text is verbatim.
- **Not a third-party human review:** These are commissioned clean-room AI referees, not human or third-party reviews. The underlying analytic theorem is Will Kirschenman's `[Kir2026]` `PROOF.md`, unchanged and unrefereed, so the asterisk on the Korenblum constant page stays.

## What referee 6's own interval checks covered

Referee 6's own interval-only code (`python-flint` Arb at 256 bits, exact `fractions.Fraction`/`fmpq`, and integer-only `int64` arrays with outward-rounded fixed-point tables) covers the entire quantitative certificate:

- **Part (a) ([src/part_a.py](src/part_a.py)):** certificate structure, exact boundary and ordering hypotheses, `tau_0` and shifted contraction ratios, analytic tail slope, zeroth-moment inequalities, first moments through `K1 = 17515` (rigorous, `referee/src/part_a.py`) plus the first-moment tail, and second moments through `K2 = 27333` (rigorous, `referee/src/part_a.py`) plus the second-moment tail.
- **Part (b) ([src/run_mj.py](src/run_mj.py), [src/mj.py](src/mj.py)):** adaptive interval branch-and-bound over the Minkowski–Jensen theorem's region (flat cap, two-contact, and three-contact cases), certifying all five Minkowski–Jensen infima and closing referee 5's caveat on the Minkowski–Jensen step.
- **Part (c) (controls):** positive control passes Part (a) and all five atoms; seven negative controls (raised `c`, lowered weights, and provably invalid `delta` values above explicit-configuration upper bounds from [src/upper.py](src/upper.py)) are rejected.

## Remaining caveat

The analytic theorem in Will Kirschenman's `[Kir2026]` `PROOF.md` is unrefereed mathematics (neither AI referee re-derived Theorem 3.3 or Lemma 4.1's numeric constants). This round inherits that exact status.

## Files in this folder

- [REFEREE.md](REFEREE.md) — referee 6 report (byte for byte)
- [src/](src/) — referee 6 interval-only checker (`core.py`, `part_a.py`, `mj.py`, `run_mj.py`, `upper.py`, `run_upper.py`, `make_perturbed.py`)
- [results/](results/) — referee 6 JSON outputs (five certified atom outputs, controls, upper bounds, sweeps)
- [logs/](logs/) — referee 6 run logs
- [earlier/](earlier/) — referee 5 report ([earlier/REFEREE.md](earlier/REFEREE.md)) and logs ([earlier/logs/](earlier/logs/))
- [sources/producer-report.md](sources/producer-report.md) — producer report read by referee 5 (paths relativised)
