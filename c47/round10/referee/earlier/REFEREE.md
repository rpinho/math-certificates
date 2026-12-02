Shipped: a clean-room referee verdict on the candidate C47 ≥ 1.7070088508278. The bound holds. My own exact checker gives the claimed periodic ratio as the identical fraction and reproduces the finite instance exactly. One caveat is in the producer's text, not the mathematics: the smear radius printed in ../c47r10/REPORT.md:12 is wrong.

# Referee report: C47 (centred maximal constant over squares, d = 2) ≥ 1.7070088508278

- Referee: Claude Opus 5.5 (claude-opus-5-5). This is the same model family as the producer, so a cross-family referee is still pending. This is AI review only; no person has reviewed it.
- Date: 2026-11-30. Job dir: `c47_referee16/`.
- Input: `../c47r10/certificates_1130/c47_3537atoms_1.7070088508278.json`, SHA-256 `81a2da8021d8bad4b30371e60b5b3a158737ec535131b9f6a925ba4418fa54c6` (re-hashed by me, match), and `../c47r10/certificates_1130/finite_pinho.json`.
- Clean room: I did not open, import or run any `.py/.c/.cpp/.dylib` from `../c47r10` or any earlier `../c47*` directory, and I ran no third-party code (Weill's, Pinho's or Tomar's). I read only the two data files above, the claimed-value JSONs (`exact_pinho.json`, `own_check.json`, `indep_weill.json`) and `../c47r10/REPORT.md`. Weill's certificate JSON was read as data for one comparison of masses.
- My code, all standard library and exact (Python `int`/`fractions.Fraction`):
  - `referee_check.py` does the witness checks, the union area (two algorithms) and the finite instance.
  - `controls.py` runs the negative controls.
  - `extras.py` checks the rounding and the cell bookkeeping.
  - `probe.py` checks the structure.
  - Outputs: `out_main.json`, `out_slabs.json`, `out_main_brute.json`, `out_all{0..3}_brute.json`, `out_controls.json`, `out_extras.json`. Logs: `log_*.txt`.

## (a) Definition match

**The quantity.** This is the live table page https://teorth.github.io/optimizationproblems/constants/47a.html, fetched 2026-11-30 ~15:52 UTC. Its definition, quoted verbatim from the rendered text:

> In $\mathbb{R}^d$ ($d\ge 1$), let $M_d$ denote the centered Hardy–Littlewood maximal operator associated to cubes, defined by
> \[M_d f(x)\ :=\ \sup_{r>0}\ \frac{1}{\lvert Q(x,r)\rvert}\int_{Q(x,r)} \lvert f(y)\rvert\,dy,\]
> where $Q(x,r)$ is a closed $\ell_\infty$ ball of radius $r$ and center $x$ in $\mathbb{R}^d$, that is, a closed cube centered at $x$, with sides parallel to the coordinate axes, and sidelength $2r$, and $\lvert\cdot\rvert$ denotes Lebesgue measure.
> Let $c_d$ be the smallest constant such that for every $f\in L^1(\mathbb{R}^d)$ and every $\alpha>0$,
> \[\alpha\,\bigl\lvert\{x\in\mathbb{R}^d:\ M_d f(x)\ge \alpha\}\bigr\rvert\ \le\ c_d\,\lVert f\rVert_1.\]
> We define $C_{47}:=c_2$, the optimal weak-type $(1,1)$ constant of the centered Hardy–Littlewood maximal operator associated to axis-parallel squares in $\mathbb{R}^2$.

So any single $f\in L^1(\mathbb R^2)$ and $\alpha>0$ give $c_2\ge \alpha|\{M_2f\ge\alpha\}|/\|f\|_1$. The cubes are closed and the level set is non-strict.

**The lemma used.** This is Tomar, "Bounds for the weak type (1,1) constant of the centred maximal operator over squares", v5 source `paper/main.tex` at tejasvi/square-maximal-weak-type@3af09fc, lines 304–318. Section 6 has `\numberwithin{equation}{section}` and lemmas share the equation counter, so `lem:rect` is Lemma 6.1 and `lem:periodic` is Lemma 6.2. Tomar credits the argument to Lin (and to Aldaz 2000, Lemma 1.1, for the smoothing). Verbatim:

> **Lemma 6.1.** Let $\mu$ be such a measure [$\mu=\sum_p m_p\delta_p$, $m_p>0$, finitely many atoms in each bounded set], let $\lambda>0$, let $S$ be a finite set of atoms of $\mu$, and let $0<\rho\le\sqrt{\mu(S)/(4\lambda)}$. Then $M\mu\ge\lambda$ on the rectangle $R_S(\rho)=\bigcap_{p\in S}Q(p,\rho)$.
>
> **Lemma 6.2.** Let $\mu$ be periodic with respect to the lattice $P_x\mathbb Z\times P_y\mathbb Z$, with finitely many atoms in the cell $C=[0,P_x)\times[0,P_y)$, and let $\lambda>0$. Let $U$ be the union of the lattice translates of finitely many rectangles $R_1,\dots,R_n$, where each $R_i$ is contained in $R_{S_i}(\rho_i)$ for a finite set $S_i$ of atoms of $\mu$ and a number $0<\rho_i<\sqrt{\mu(S_i)/(4\lambda)}$. Then $c_2\ge\lambda\,|U\cap C|/\mu(C)$.

**I re-derived the proof; it is correct.** Truncate to $B_N=[0,NP_x)\times[0,NP_y)$. Replace each atom $m\delta_p$ by $m(2\varepsilon)^{-2}\mathbf 1_{Q(p,\varepsilon)}$ to get $f_\varepsilon\in L^1$ with $\|f_\varepsilon\|_1=N^2\mu(C)$. Take $x$ in an inner cell (index in $[q,N-q)$) with $x\in R_i+t$. Every $p\in S_i+t$ has $|p-x|_\infty\le\rho_i\le q\min(P_x,P_y)$, so $p\in B_N$, and $Q(p,\varepsilon)\subset Q(x,\rho_i+\varepsilon)$. Hence $M f_\varepsilon(x)\ge\mu(S_i)/(4(\rho_i+\varepsilon)^2)\ge\lambda$ whenever $4\lambda(\rho_i+\varepsilon)^2\le\mu(S_i)$. The inner cells contribute $(N-2q)^2|U\cap C|$ to $|\{Mf_\varepsilon\ge\lambda\}|$. The definition above with $\alpha=\lambda$ then gives $c_2\ge\lambda(N-2q)^2|U\cap C|/(N^2\mu(C))$. This holds for each fixed finite $N$; no limit is needed, and section (c) uses one fixed $N$.

**Hypotheses checked for this measure.** The format is c47-witness-rectangles-v1. Its fields, read from the file and from Weill's README at 0f9cffe: `measure.{Px,Py,lam,pts[[x,y,m]]}` and `witnesses[{box:[xa,xb,ya,yb], radius:r, rectangle:[x0,x1,y0,y1]}]`. The README says "the periodic mass in B exceeds 4r², and the square of radius r about every point of R contains B".

| Hypothesis | Check | Result |
|---|---|---|
| μ periodic with lattice $P_x\mathbb Z\times P_y\mathbb Z$, $P_x,P_y>0$ rational | `out_extras.json` `Px>0,Py>0` | Px = 4110107970527761/1250000000000000, Py = 6865738785201227/2500000000000000, both > 0 |
| finitely many atoms in $C=[0,P_x)\times[0,P_y)$, all $m_p>0$ | `probe.py` | 3,537 atoms, 0 outside the half-open cell, 0 with m ≤ 0 |
| no two listed atoms lattice-equivalent (so μ(C) = Σ listed masses) | `out_extras.json` `distinct_mod_lattice` | 3,537 distinct classes |
| λ > 0 | file `lam` | λ = 1 |
| $S_i$ is a finite set of atoms of μ | S_i = every periodic atom in the closed box | finite (bounded box) |
| $0<\rho_i$ and $4\lambda\rho_i^2<\mu(S_i)$ (strict) | `out_main.json` W1, W2 | 0 failures among 21,380 |
| $R_i\subset R_{S_i}(\rho_i)$ | W3: $R_i\subset[x_b-\rho,x_a+\rho]\times[y_b-\rho,y_a+\rho]$, which lies inside $\bigcap_{p\in\text{box}}Q(p,\rho)$ | 0 failures; 0 degenerate rectangles |

## (b) The ratio

I recomputed everything from the definition in `referee_check.py`.

**Box mass.** The exact periodic mass in each closed box is computed over all lattice images of all atoms in a window that covers every box (asserted in code). The coordinates are scaled to integers by their common denominator, 10^16; the masses are scaled by theirs. The count is an offline 2-D dominance count with a Fenwick tree. Closed boundaries are handled by integer ±1.

**Independent mass check.** I wrote a separate direct enumerator, `box_mass_brute`, which uses ceil/floor of $(a-x)/P$ per atom in Fractions. It agrees on 796 sampled witnesses (600 random plus the 200 tightest), with 0 mismatches (`out_main_brute.json`). I then ran the brute enumerator on **all 21,380 witnesses**, in 4 shards of 5,345 at about 208 s each. It found 0 mismatches against the Fenwick masses (`out_all{0..3}_brute.json`). Every box mass has therefore been computed by two independent methods.

**Union area.** U is the union of all lattice translates of every rectangle, clipped to the cell. The code checks for wrapping: 0 rectangles extend past the closed cell, so 0 pieces were wrapped or clipped. Translates by non-zero lattice vectors therefore meet C only in boundary lines of measure zero, and |U∩C| = |⋃R_i|. The half-open versus closed cell edge does not change the area. I computed the area with two algorithms: an x-sweep with a coverage-count segment tree (`out_main.json`, 0.49 s), and a per-x-slab merge of y-intervals (`out_slabs.json`, 7 s). The two give identical fractions.

| Quantity | Mine | Claimed (`exact_pinho.json`) | Equal |
|---|---|---|---|
| μ(C) | 5286045847623581/1000000000000000 | 5286045847623581/1000000000000000 | yes |
| \|U∩C\| | 71490162176050455516978144942234743464163519001788796704943829/7922816251426433759354395033600000000000000000000000000000000 | same string | yes |
| ratio q = λ\|U∩C\|/μ(C) | 71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000 | same string (the one in the job spec) | yes |
| q (30 digits) | 1.707008850827872501808551366289… | 1.7070088508278725 | yes |
| min strict mass slack min(μ(S)−4r²) | 804805843850065835299/40564819207303340847894502572032000000000000000 ≈ 1.98e-26 (witness 15593, r ≈ 2.79e-4) | same string | yes |

- Containment is tight on at least one witness: the minimum containment margin is exactly 0. That is allowed, because the squares are closed and the lemma asks for ⊂, not strict inclusion.
- Peak RSS was 115 MB and the full run took 3.7 s (`log_main.txt`, `/usr/bin/time -l`).

## (c) The finite instance

The finite instance in `finite_pinho.json` uses k = 2, N = 188354898718809 and ε = 804805843850065835299/4263923838306571196752659241500672000000000000000 ≈ 1.887e-28. I reproduced every number exactly (`out_main.json` → `finite`):

- **Boundary margin.** k·min(Px,Py) = 2·Py ≈ 5.49, which is at least max r = 51370630146006387565/2^64 ≈ 2.785, so the condition holds. k = 1 would not suffice, because Py ≈ 2.746 < 2.785. The max radius matches the JSON.
- **Smearing.** I checked $4\lambda(r_i+\varepsilon)^2\le\mu(S_i)$ exactly for all 21,380 witnesses with this ε: 0 failures, and 0 even under the strict version. This check is stronger than the JSON's "proof" sentence, which bounds the increase by 4λ(2Rmax+1)ε.
- **L¹ norm and atom count.** ‖f_ε‖₁ = N²μ(C) = 187536050330253937160760994982093071070560461/10^15, and the atom count is N²·3537 = 125484157561045580405753388687297. Both match the JSON.
- **Finite ratio.** q((N−4)/N)² = 101451883229446825116877689420081259201893224773122841314892539437357059053790090147528309/59432546691394460530032609331082846840789946219662930717655254461877059584000000000000000. This is string-identical to `finite_ratio_lower_bound`.
- **Margin over the claim.** The finite ratio exceeds 8535044254139/5·10^12 = 1.7070088508278 by about 1.29e-27. The margin is tight but exact. The smallest N that works with this q and k is 188354898718806 (binary search, exact), so the chosen N has 3 cells of slack.

This f_ε is therefore one explicit integrable function, and the definition gives C47 ≥ q((N−4)/N)² > 1.7070088508278 directly.

## (d) Anything else

- **Periods.** Both are exact positive rationals (above).
- **Atoms.** 0 atoms lie outside [0,Px)×[0,Py), and 0 lie on the x = 0 or y = 0 edges. There are 0 duplicate positions, and all 3,537 atoms are distinct mod the lattice. 0 masses are zero or negative.
- **Tiny masses.** 44 atoms have mass ≤ 1e-12, and 43 of them have exactly 1e-15. They are positive, so this is valid; I note it only for information.
- **Wrapped rectangles.** None. All 21,380 rectangles lie in the closed cell, with 0 pieces wrapped or clipped. The checker would have wrapped them if needed.
- **Boxes.** Boxes extend outside the cell (x ∈ [−2.15, 5.44], y ∈ [−2.78, 5.53]). Their mass is counted over all periodic images, and the window covers every box (assertion in `box_masses_fenwick`).
- **Rounding of the claimed decimal.** Exactly, 17070088508278/10^13 < q_N < q < 17070088508279/10^13 (`out_extras.json`). So 1.7070088508278 is q truncated downward, and it is strictly below the finite ratio.
- **Masses versus Weill's.** The masses are identical to Weill's 0f9cffe certificate: same list, same order (`extras` comparison). The periods changed and 3,465 positions moved, consistent with the job description.
- **Gain.** q − q_Weill = 9.3767e-5, and the claim minus the printed table value 1.7069150840375 is 9.37667903e-5.
- **Negative controls** (`controls.py` → `out_controls.json`). My checker rejects each mutation:
  - Mass −1e-12 on one atom in the tightest box: 5,408 witnesses fail the strict mass condition.
  - Radius +2^-70 on the tightest witness: 1 fails. At 2^-90 and 2^-80 the perturbation lies inside its 2e-26 slack and correctly passes.
  - One zero-margin rectangle widened by 1e-30: 1 containment failure.
  - Px + 1e-16: 6,901 mass failures.
  - Claim + 1e-13: the finite check fails.
  - Dropping witness 21369 lowers the ratio to 1.7070088452165. Dropping witness 0 does not change the area, because that rectangle is redundant.
- **CAVEAT 1, text error.** ../c47r10/REPORT.md:12 prints the smear radius as `804805843850065835299/42639238383065711967526592415006720000` ≈ 1.89e-17. That value **fails** the smearing condition for 21,142 of 21,380 witnesses (`out_controls.json` C7). The artifact `finite_pinho.json` carries the correct value, ≈ 1.89e-28, which passes all witnesses. The REPORT string has lost 11 zeros from the denominator. This does not affect validity, but the text must be corrected before any publication.

## (e) Prior art (read-only, 2026-11-30 ~15:55 UTC)

- **teorth/optimizationproblems open PRs.** No open PR touches 47a: I filtered `gh pr list --state open --limit 400` on files matching `47a` and got none. The newest open PRs are #486, #485, #484, #483, #481, #480, #479 and #478, on other constants.
- **Recently merged or closed PRs touching 47a.**
  - #468 (merged 2026-11-29T20:00Z) consolidates #321, #341, #350, #392, #401, #405 and #423.
  - #405 (Weill 1.7069150840375*), #392, #350, #341, #321, #401 and #423 were all closed 2026-11-29 as part of that consolidation.
  - `constants/47a.md` on main lists lower bounds up to 1.7069150840375 (grep of all 1.70… values), and nothing higher.
- **Live page.** The strongest proposed lower bound is ">1.7069150840375*" [Wei2026].
- **cweill/c47-lower-bound.** The head is 0f9cffe (2026-11-27T12:02Z, "Certificate: 3,537 atoms, C_47 > 1.7069150840375"), and nothing newer.
- **Other sources.** AndreRoehrig/optimization-constants-certificates is at head 812a0aa (2026-11-24). tejasvi/square-maximal-weak-type is at head 3af09fc (2026-10-28). `gh search code c47-witness-rectangles-v1` finds only cweill and rpinho files.
- **Conclusion.** Nothing at or above 1.7070088508278 has appeared publicly. The candidate would be new under the table's definition: it beats the printed >1.7069150840375 by 9.38e-5. It is unpublished and unrefereed by a human.

## What was and was not checked

- **Checked in full.** Every witness passed the radius, strict-mass and containment checks. The box masses were checked by Fenwick for all 21,380 witnesses and by direct enumeration (see (b) for coverage). The union area was computed by two algorithms. I also checked the ratio, the finite instance, the per-witness smear condition, the rounding and the structural items in (d).
- **Not checked.**
  - I did not rerun Lin's Lean formalization or Tomar's Lean proof. I relied on my own reading of the half-page proof of Lemma 6.2, which is elementary.
  - I did not review the producer's search code. It is not needed, because only the certificate enters the proof.
  - Tomar's paper is an unrefereed preprint, but the lemma is self-contained and its proof is re-derived above.

## Rubric

- **CONTROLS:** No assumption overrode the controls. My six mutations were all rejected, or changed the ratio as expected (`out_controls.json`, C1–C6). Two radius perturbations inside the measured slack correctly passed; I reported them rather than dropping them, and re-ran at 2^-70.
- **CONTRADICTING:** One contradicting item was found and is kept: the REPORT.md:12 smear radius fails 21,142 witnesses (`out_controls.json` C7). It contradicts the text, not the artifact, whose ε passes 21,380 of 21,380. Nothing else disagreed. Segment-tree and slab areas are equal (`out_main.json` vs `out_slabs.json`), and Fenwick and brute masses are equal (`out_main_brute.json`, `out_all*_brute.json`).
- **LABELS:** No label was trusted unchecked. The claimed fractions in `exact_pinho.json` and `finite_pinho.json` were recomputed from the raw atoms and boxes and compared as strings. The format semantics were checked against Lemma 6.2's hypotheses, not taken from the README. The "masses unchanged" claim was checked against Weill's raw JSON.

**Did I find something new?** No. This is a referee check; the candidate result belongs to the producer.

Reproduce (from this directory; ~4 s plus ~minutes for brute-all):
```
C=../c47r10/certificates_1130/c47_3537atoms_1.7070088508278.json; FN=../c47r10/certificates_1130/finite_pinho.json
python3 -I referee_check.py $C $FN out_main.json fenwick
python3 -I referee_check.py $C $FN out_slabs.json slabs
python3 -I referee_check.py $C $FN out_main_brute.json brute-sample
for a in 0 1 2 3; do cp out_main_masses.json out_all${a}_masses.json; python3 -I referee_check.py $C $FN out_all${a}_brute.json brute-sample $a/4; done
python3 -I controls.py $C $FN; python3 -I extras.py $C
```

Caveats:
1. ../c47r10/REPORT.md:12: the printed smear radius is wrong (≈1.89e-17; it fails 21,142 witnesses). The correct value is in ../c47r10/certificates_1130/finite_pinho.json:7 (≈1.89e-28; it passes all). This is a text fix only.
2. AI-only review by the same model family as the producer (claude-opus-5-5). A cross-family referee and human review are still pending, as stated in the job spec.

VERDICT: HOLDS WITH CAVEATS
