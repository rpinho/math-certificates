RESULT: yes
Shipped: a certified C47 lower bound > 1.7070088508278 (3,537-atom periodic measure, 21,380 witness rectangles), +9.38e-5 over the table's 1.7069150840375; exact certificate passes Weill's, Pinho's and this job's checkers with the identical fraction.
NEW: yes — beats the printed table value >1.7069150840375* [Wei2026] under the same C47 definition, the same certificate format (c47-witness-rectangles-v1) and the same finite-period argument. Candidate, unrefereed; AI-produced (search, producer and the third checker written by the same agent in this job).

## The bound

Periodic ratio (exact):

q = 71490162176050455516978144942234743464163519001788796704943829 / 41880369947337325680536644258650678468647321600000000000000000 = 1.70700885082787…

- Margin over Weill's periodic ratio 1.70691508403752643…: **+9.3767e-5**. Over the printed 1.7069150840375: +9.3767e-5.
- Finite function: Pinho's `finite_instance.py` with claim 1.7070088508278 gives boundary k = 2 cells, N = 188354898718809 cells per side, smear radius 804805843850065835299/42639238383065711967526592415006720000, and q((N−4)/N)² > 1.7070088508278 (`certificates_1130/finite_pinho.json`).
- Measure: 3,537 positive rational atoms; total cell mass 5286045847623581/10^15 (identical to Weill's: masses were not changed); periods Px ≈ 3.2880864, Py ≈ 2.7462955 (exact rationals in the file).
- Certificate: `certificates_1130/c47_3537atoms_1.7070088508278.json`, SHA-256 `81a2da8021d8bad4b30371e60b5b3a158737ec535131b9f6a925ba4418fa54c6` (10.6 MB).

## Verification (all on the final file)

| Checker | Result | Output |
|---|---|---|
| Pinho `verify_exact.py` (rpinho/math-certificates ff861fe, c47/round9, unmodified), claim 1.7070088508278 | PASS, 21,380 rectangles, 622 s | `certificates_1130/exact_pinho.json` |
| Pinho `finite_instance.py` | PASS, finite ratio > claim | `certificates_1130/finite_pinho.json` |
| Weill `independent_check.py` (cweill/c47-lower-bound 0f9cffe, unmodified) | PASS, same fraction | `certificates_1130/indep_weill.json` |
| This job's `check_c47.py` (written separately from the search/producer code: integer-scaled bisect box counts, slab-merge union) | PASS, same fraction | `certificates_1130/own_check.json` |

All three report the identical fraction (string equality checked in Python).

Commands (from `w/`):
```
C=../certificates_1130/c47_3537atoms_1.7070088508278.json; P=src/mc/c47/round9
python3 -I -B $P/verify_exact.py $C --claim 1.7070088508278 --out final/exact_pinho.json
python3 -I -B $P/finite_instance.py $C final/exact_pinho.json final/finite_pinho.json --claim 1.7070088508278
python3 -I -B src/weill/independent_check.py $C
python3 -I -B checker/check_c47.py $C --claim 1.7070088508278
```
(`w/final.sh CERT CLAIM` runs all four.) Sources: `git clone https://github.com/cweill/c47-lower-bound` @0f9cffe; `rpinho/math-certificates` @ff861fe, sparse `c47/round9`.

## Controls

- Reproduction: Weill's certificate → exactly 5718898815054559010101290961477464828771919605743034662855581/3350429595786986054442931540692054277491785728000000000000000 under Pinho's verifier (`w/repro/weill_exact.json`), Weill's checker (`w/repro/weill_independent.json`) and ours; his `finite.json` N = 516653004122147 reproduced. Our round-9 452-atom certificate → 22878843460258009274861600625288681562329176839147945011303/13414024367090776613897918866165655414442557440000000000000 = 1.7055913150409… (`w/repro/r9_exact.json`, and our checker).
- Perturbed measure (all masses × (1 − 10⁻⁹), regenerate with `python w/make_controls.py CERT w/controls/ctl` -> `ctl_perturbed.json`): refused by all three checkers ("witness lacks strict mass margin"; `certificates_1130/controls/exits.txt`, `own_perturbed.json`, `pinho_perturbed.json`, `weill_perturbed.txt`).
- One rectangle removed (witness 21369, `ctl_minus1.json` from the same command): ratio drops to 1.7070088452165… under our checker and Weill's (`weill_minus1.txt`), and Pinho's verifier with the full fraction as claim returns FAIL "below claim" (`pinho_minus1.json`).
- Pinho's `rejection_controls.py` with the exact fraction as claim: all 7 corrupted certificates refused (raised claim, mass −1%, oversized radius, expanded rectangle, atom outside cell, zero mass, duplicate atom; `certificates_1130/controls/rc.out`).

## How it was found (starting from Weill's measure; credit: Weill [Wei2026], Röhrig [R2026d], our round 9 #350, Tomar/Lin for the method)

1. **Witness completion (no change to the measure).** Monte Carlo on Weill's cell: 11 of 320 uncovered sample points had Mμ > 1 (max 1.0158), so his 9,308 witnesses miss part of {Mμ > 1}. For the uncovered pieces of the union (float sweep, `w/cpp/holes2.cpp`), the ℓ∞-distance prefix of atoms around a sample point gives the exact test Mμ(x) > 1; the best prefix box becomes a new exact witness (`w/add_witnesses.py`). On Weill's unchanged measure: 1.7069150840 → 1.7069491402 → 1.7069764447 → 1.7069790505 (exact, Weill's checker; `w/logs/harvest_h.log`).
2. **(a) Local re-optimisation under the exact objective.** Clusters (member atom images of every witness box) fixed; greedy coordinate ascent over atom x/y positions and both periods, with the exact union area evaluated incrementally on the torus (only the symmetric-difference strips of changed rectangles; `w/cpp/opt.cpp`). Incremental and full sweeps agree to ~1e-14. Up to four chains (step 1e-7/1e-6/3e-6, forward/reverse order) ran; the best chain was kept. Rounds: opt 1200 s → 1.70699680541; harvest → 1.70700112756; opt (3 chains, 1500 s) → 1.70700547493; harvest + opt (4 chains, 1500 s) → 1.70700838251; final harvest ×2 → **1.70700885083**. Every number here is an exact checker value of a certificate produced in exact rationals (`w/certify_opt.py`), equal to the float search value.
3. **What did not work.** Mass moves: each atom lies in 3,300–4,400 clusters (4,228 boxes hold >1,000 atoms each), so a mass move changes thousands of rectangles; an exposure-gradient + line-search variant (`w/cpp/opt2.cpp`) gained ~1e-9 per iteration with the line search always at its smallest step (kink-dominated). **(b) growth** by greedy single-atom insertion into the largest uncovered pieces (`w/cpp/insert.cpp`): v1 found 2 profitable insertions in ~1,500 holes (too slow), v2 found 0 in the 6,000 largest holes — growth was stalled at this state and no atoms were added. (c) was used only as witness-family completion; no cell shape change was tried.

The gain is about two-thirds from completing the witness family (+6.4e-5 at Weill's unchanged measure) and one-third from position/period re-optimisation plus further completion (+3.0e-5). Per-cycle gains were shrinking (last opt cycle +2.9e-6, last two harvest rounds +4.7e-7), so the search was stopped rather than ground further.

## Rubric

- CONTROLS: No assumption overrode the controls. Perturbed-mass and one-rectangle-removed certificates are refused by all three checkers (`certificates_1130/controls/exits.txt`: pinho perturbed exit 1, weill perturbed exit 1, pinho minus1 exit 1; `own_perturbed.json`/`own_minus1.json` FAIL; Weill's minus1 L = 1.7070088452 < q); Pinho's 7-case suite all refused (`rc.out`, 7/7 returncode 1). Both reproduction targets matched exactly (`w/repro/`).
- CONTRADICTING: Nothing contradicting was dropped. The negative results are reported above: mass moves (~1e-9/iter, `w/cpp/opt2.cpp` test log in STATUS.md), insertion 0/6,000 holes. One float/exact mismatch was seen and explained: the float model for k1 clusters read 1.70700116 while the exact k1_h3 certificate gave 1.7070011276, because the float model includes wrapped rectangle pieces the certificate lacked; the next certified file (k2_c, 1.707005474934396) matched its float value exactly. The three checkers never disagreed (identical fractions on Weill's file, round 9 and the final file).
- LABELS: No label trusted unchecked. The table value 1.7069150840375 and Weill's fraction were recomputed by three checkers from his raw certificate; the printed claim 1.7070088508278 is checked as a strict inequality by Pinho's `finite_instance.py` (finite ratio > claim) and our checker; the "missing witnesses" claim is not a float observation but the exact ratio increase of certificates whose measure (atoms, masses, periods) is identical to Weill's (Python dict equality checked for w1, h_1, h_2).

## Prior art (PRIOR_ART.md)
Rechecked at 10:46 EST: teorth/optimizationproblems open PRs (newest #485, #484, #483, #481, #480) contain no 47a change; `constants/47a.md` on main still lists >1.7069150840375 as the strongest lower bound; cweill/c47-lower-bound head still 0f9cffe (2026-11-27). `gh search code c47-witness-rectangles-v1`: only Weill's and Pinho's repos.

Rule 2 (trivial/simple baseline) does not apply: this is an exact certificate, not a predictive score; no statistical holdout applies because every witness is checked exactly.

## Limitations
- Unrefereed, computer-assisted; the third checker, the search and the producer were written by the same agent in this job (the other two checkers are Pinho's round-9 and Weill's, unmodified).
- Local search only; no optimality claim. Masses are Weill's; only positions, periods and the witness family changed.
- 10.6 MB certificate (Weill's is 4.8 MB) because of 21,380 witnesses.

## Next steps
- Mass optimisation needs a smarter scheme than per-atom moves, e.g. a split of the big shared clusters, or an LP on mass increments over the exposed-edge linearisation with trust regions.
- Growth: insertion of atom pairs/clusters rather than single atoms; Weill's smoothed-gradient rounds after insertion.
- Publication (PR to teorth/optimizationproblems, certificate repo) is not authorized in this job; it needs Ricardo's review.

Resources: peak RSS ~1.4 GB per optimizer chain (4 chains ≈ 5.6 GB), ≤ 6 cores at nice 10; wall time 08:14–10:55 EST.
