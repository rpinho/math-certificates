# C47: centred Hardy–Littlewood maximal constant over squares, round 10

C47 is the optimal weak-type (1,1) constant of the centred Hardy–Littlewood maximal operator over axis-parallel squares in the plane, as defined on [Tao page 47a](https://teorth.github.io/optimizationproblems/constants/47a.html).

This packet gives **C47 > 1.7070088508278** (rigorous exact arithmetic, finite_instance.py and referee/referee_check.py). The printed margin is **0.0000937667903** over Charles Weill's **1.7069150840375** [Wei2026] and **0.0014175358278** over my round-9 **1.7055913150** [Pinho2026b] (rigorous decimal subtraction, comparison.py; the earlier printed values are cited from the table). The asterisk stays pending human or third-party replay.

The measure is Weill's 3,537-atom periodic measure with his masses unchanged. This round adds witness rectangles and moves atom positions and the two periods; it changes no mass. The certificate has 3,537 positive rational atoms and 21,380 witness rectangles (rigorous counts, referee/referee_check.py).

## The two values

The directly checkable finite value, the ratio of one explicit integrable function, is (rigorous, finite_instance.py and referee/referee_check.py)

    101451883229446825116877689420081259201893224773122841314892539437357059053790090147528309/59432546691394460530032609331082846840789946219662930717655254461877059584000000000000000

Its decimal expansion begins 1.70700885082780… (rigorous downward prefix, comparison.py). It uses h = 2 boundary cells and a block of N = 188,354,898,718,809 cells per side, with the exact smear radius in [certificates/finite_pinho.json](certificates/finite_pinho.json). This is the value in the Bound column.

The periodic limit is (rigorous, verify_exact.py, check_c47.py and referee/referee_check.py)

    q = 71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000

Its decimal expansion begins 1.707008850827872… (rigorous downward prefix, comparison.py). Letting N grow in the argument of [PROOF.md](PROOF.md) gives C47 ≥ q.

Certificate: [certificates/c47_3537atoms_1.7070088508278.json](certificates/c47_3537atoms_1.7070088508278.json), SHA-256 `81a2da8021d8bad4b30371e60b5b3a158737ec535131b9f6a925ba4418fa54c6`, format c47-witness-rectangles-v1 (Weill's format).

## What this round adds

Weill's certificate lists 9,308 witness rectangles. Sampling his cell showed points where the maximal function exceeds the level but no listed rectangle covers them. For those uncovered pieces the search took the best box of nearest atoms around a sample point and added it as a new exact witness. On his unchanged measure (same atoms, masses and periods) this alone raises the periodic ratio by about 6.4 × 10^-5 (estimate, comparison.py; the difference of two exact checker values in [sources/intermediate-history.json](sources/intermediate-history.json)).

The search then kept the masses fixed and re-optimised atom positions and both periods under the exact union-area objective, with further witness completion between rounds. That adds about 3.0 × 10^-5 (estimate, comparison.py; same source). Mass moves and single-atom insertions were tried and gave nothing useful; see [PRIOR_ART.md](PRIOR_ART.md).

## Checks

- verify_exact.py, rejection_controls.py and finite_instance.py are my round-9 checkers, copied unchanged from c47/round9.
- check_c47.py was written by the producing agent separately from its search code.
- Charles Weill's own checker, [his checker script at commit 0f9cffe](https://github.com/cweill/c47-lower-bound/blob/0f9cffe50585f3d41cac46055f739dba47931c71/independent_check.py), unmodified, returns the identical fraction. It is not shipped here; [REPRODUCE.md](REPRODUCE.md) says how to fetch it.
- The current clean-room AI referee (OpenAI gpt-6.2-astra) checked every witness, the union area, the finite instance and rounding with its own exact checker. It returned HOLDS WITH CAVEATS. Its only caveat concerns three extra files hashed during input identification. The earlier same-model report and both verdicts are described in [referee/README.md](referee/README.md).

All four exact checkers return the same fraction q. Replay outputs and peak memory are in [release_validation/summary.json](release_validation/summary.json).

The programs check finite rational inequalities. The written argument in [PROOF.md](PROOF.md) supplies the reduction to an integrable function. No optimality claim is made.

Credit: **Charles Weill** for the 3,537-atom measure, its masses and his checker; **André Röhrig** for the 452-atom measure Weill grew from; my round 9; **T. S. Tomar**'s [Lemma 6.2](https://doi.org/10.5281/zenodo.23716077), following **Yongxi Lin**; **J. M. Aldaz** for the smoothing. See [CREDITS.md](CREDITS.md).

[MANIFEST.json](MANIFEST.json) and [SHA256SUMS](SHA256SUMS) list every file.
