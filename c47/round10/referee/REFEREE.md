# Referee report on the candidate C47 lower bound

**The bound holds.** The supplied finite function proves the strict inequality \(C_{47}>1.7070088508278\). Its certified ratio exceeds that decimal by \(1.2883389627368385\ldots\times10^{-27}\). The periodic limit gives \(C_{47}\ge 1.70700885082787250180855\ldots\), with the exact rational value in (b). There is one procedural caveat, documented below.

## (a) Definition and periodic reduction

The live table defines the entry verbatim:

> We define
>
> \[C_{47}\ :=\ c_2,\]
>
> the optimal weak-type $(1,1)$ constant of the centered Hardy–Littlewood maximal operator associated to axis-parallel squares in $\mathbb{R}^2$.

Its displayed operator and inequality are

\[
M_d f(x)\ :=\ \sup_{r>0}\ \frac{1}{\lvert Q(x,r)\rvert}\int_{Q(x,r)} \lvert f(y)\rvert\,dy,
\qquad
\alpha\,\bigl\lvert\{x\in\mathbb{R}^d:\ M_d f(x)\ge \alpha\}\bigr\rvert\ \le\ c_d\,\lVert f\rVert_1.
\]

Here \(c_d\) is the least admissible constant over all integrable \(f\) and positive \(\alpha\). The cube \(Q(x,r)=x+[-r,r]^d\) is closed and axis-parallel. In dimension two its area is \(4r^2\). The table uses the non-strict level set. The witnesses here give strict exceedance even after smearing. [Live table](https://teorth.github.io/optimizationproblems/constants/47a.html) · [Pinned definition](https://github.com/teorth/optimizationproblems/blob/499ebd1e32/constants/47a.md#description-of-constant)

**Tomar v5, §6, Lemma 6.2, following Lin.** Let a positive atomic measure be periodic under \(P_x\mathbb Z\times P_y\mathbb Z\), with positive periods and finitely many atoms in \(C=[0,P_x)\times[0,P_y)\). Fix \(\lambda>0\). For each of finitely many rectangles \(R_i\), there must be a finite set of atoms \(S_i\) and a radius \(0<r_i<\sqrt{\mu(S_i)/(4\lambda)}\) such that \(R_i\subseteq\bigcap_{p\in S_i} Q(p,r_i)\). If \(U\) is the union of all lattice translates of the rectangles, then \(c_2\ge\lambda |U\cap C|/\mu(C)\). Lemma 6.1 gives the local containment argument. Section (c) gives the finite-function proof here. Lin's construction used a finite block of a weighted lattice and spread each retained mass over a square. [Tomar, Lemmas 6.1–6.2 and proof](https://github.com/tejasvi/square-maximal-weak-type/blob/3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a/paper/main.tex#L304-L318) · [Lin, construction and smoothing](https://github.com/CoolRmal/centered-maximal-constant/blob/72c022b/docs/PROOF.md#L121-L146)

The file's format is `c47-witness-rectangles-v1`. Under `measure`, `Px, Py, lam, pts` specify the two periods, level and triples \((x,y,m)\). Periodic extension of the 3,537 distinct positive masses in (d) is locally finite. The level is exactly 1. Each of 21,380 `witnesses` supplies `box, radius, rectangle`. For each closed box \(B_i\), take \(S_i\) to be **all periodic atom images in that box**. The mass and containment checks below verify the two remaining hypotheses for every row. [Weill's format description](https://github.com/cweill/c47-lower-bound/blob/0f9cffe/README.md) · [Independent checker](referee_check.py)

## (b) Every witness and the union area

The candidate SHA-256 is `81a2da8021d8bad4b30371e60b5b3a158737ec535131b9f6a925ba4418fa54c6`. I parsed the data as exact fractions. For range sums and the area sweep I cleared denominators exactly, using a coordinate denominator and a separate weight denominator. Integer division was checked for zero remainder.

- **Mass.** The extrema of the raw boxes require tile indices \(-1\ldots1\) in \(x\) and \(-2\ldots2\) in \(y\). I generated all 15 translates of the atom list. Each image has a unique home tile by the half-open convention. Both ends of each box query were inclusive on both axes. All 21,380 values of \(\mu(S_i)-4r_i^2\) were positive. The smallest, at zero-based row 15593, was exactly `804805843850065835299/40564819207303340847894502572032000000000000000`.
- **Radii and containment.** All radii were positive. For \(B=[a,b]\times[c,d]\) and \(R=[l,h]\times[s,t]\), the greatest required distance between a centre in \(R\) and a point in \(B\) is \(\max(h-a,b-l,t-c,d-s)\). It was at most \(r\) in every row. In fact equality occurred in all 21,380 rows. Closed witnessing squares include these extreme points. Strictness comes from the mass inequality.
- **Area.** Every centre rectangle had positive width and height and lay in the closed cell. I swept the rectangle starts and ends in \(x\), partitioning \(y\) at every distinct endpoint. A segment tree maintained the total length covered at least once. Each slab contributes its width times that length. Events at the same \(x\) enclose zero area. Removing the upper and right edges for integration changes no area. The sweep ended with every cover count zero. [Checker, union sweep and box queries](referee_check.py) · [Exact output](candidate_result.json)

| Quantity | Claimed or implied by the claim | Recomputed from atoms and rectangles |
|---|---|---|
| Cell mass \(M\) | `5286045847623581/1000000000000000` | `5286045847623581/1000000000000000` |
| Union area \(A\) | \(M\) times the claimed \(q\) | `71490162176050455516978144942234743464163519001788796704943829/7922816251426433759354395033600000000000000000000000000000000` |
| \(q=A/M\) | `71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000` | `71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000` |

The raw witness certificate has no precomputed area field. The sweep gives \(A=9.0233270477753762362\ldots\), exactly the area implied by the claimed mass and ratio. It leaves \(0.0067298177021118640\ldots\) square units uncovered in the cell. This is sufficient certified coverage for a lower bound. [Exact area and complement](candidate_result.json)

## (c) The finite instance

Take the atoms in \([0,NP_x)\times[0,NP_y)\) with \(N=188354898718809\). The largest radius is `51370630146006387565/18446744073709551616`. It exceeds the smaller period, but is less than twice that period. Thus \(k=\lceil r_{\max}/\min(P_x,P_y)\rceil=2\). Any witnessing atom for a centre in a cell indexed \(k\le i,j<N-k\) lies in the retained block. The centre lies at least \(k\) periods from the low edges and strictly below the start of the high boundary band. This also deals with atoms exactly on tile edges.

Replace each retained mass \(m\delta_p\) by \(m\mathbf1_{Q(p,\varepsilon)}/(4\varepsilon^2)\), with the supplied radius
`804805843850065835299/4263923838306571196752659241500672000000000000000`, or about \(1.8874770619\times10^{-28}\). The sum is a nonnegative compactly supported integrable function. Overlaps add, and the smears can extend past the block. Every witnessing square enlarged from \(r_i\) to \(r_i+\varepsilon\) contains the complete smears of its witnessing atoms. I checked \(\mu(S_i)-4(r_i+\varepsilon)^2>0\) separately for every row. The minimum is \(1.9839575076305971\ldots\times10^{-26}\). The file's uniform estimate also holds: \(4(2r_{\max}+1)\varepsilon\) is exactly one quarter of the smallest unsmeared slack, and \(0<\varepsilon<1\). [Exact margins](candidate_result.json)

The finite sum has `125484157561045580405753388687297` atoms before smearing and norm `187536050330253937160760994982093071070560461/1000000000000000`, from \(3537N^2\) and \(N^2 M\). The inner cells contribute at least \((N-4)^2 A\) to the level set at 1. Thus the finite function certifies the lower bound

\[
q\left(\frac{N-4}{N}\right)^2
=1.7070088508278000000000000012883389627368385\ldots .
\]

Its exact excess over the target is
`76569265557199864970328257082281194773855911088382941823893109/59432546691394460530032609331082846840789946219662930717655254461877059584000000000000000`.
The recomputed finite fraction, maximum radius, norm and atom count agree with lines 8–11 of the supplied finite file. Its line 12 floating-point display has the same digits as the target. Only the exact difference establishes strictness. The same construction works for arbitrarily large \(N>4\) with fixed \(k,\varepsilon\). Taking the limit certifies \(C_{47}\ge q\). [Finite input](../c47r10/certificates_1130/finite_pinho.json) · [Recomputed finite fraction](candidate_result.json)

## (d) Boundary conventions, atom checks and rounding

| Raw-data check | Result |
|---|---|
| \(P_x,P_y\) | `4110107970527761/1250000000000000`, `6865738785201227/2500000000000000` |
| Out-of-cell atoms / duplicate locations / nonpositive masses | 0 / 0 / 0 among 3,537. Minimum mass is \(10^{-15}\). |
| Centre rectangles crossing the boundary | 0. Exactly 3,554 touch a cell edge. Other translates can meet the cell along null edges. |
| Atom boxes reaching another half-open tile | 7,557. Their mass sums include the corresponding periodic images. |
| Comparison with Weill by atom index | All 3,537 masses agree, 3,465 positions and both periods differ. Witness count increased from 9,308 to 21,380. |
| Thirteen-place decimal | Downward truncation of \(q\) gives 1.7070088508278. Nearest rounding would give 1.7070088508279, above this certified ratio. |

[Boundary and rounding counts](candidate_result.json) · [Direct comparison with baseline atoms](controls_result.json)

## (e) Prior art and verdict

On Dec 1, 2026 in New York (Dec 2 UTC), the strongest lower bound on the live table was Weill's **1.7069150840375**. I reproduced its exact periodic ratio \(1.70691508403752643035\ldots\) and its strict finite bound from the public data using the same new checker. The candidate improves the printed value by **0.0000937667903**. PR 468 integrated Weill's PR 405, Röhrig's PR 392, and the earlier contributions. Of all 18 open PRs, only 501 changed the 47a page, proposing an upper bound. Weill's HEAD was still `0f9cffe50585f3d41cac46055f739dba47931c71`. I found no public lower bound at or above the target in these sources. **New relative to the printed table: yes. New construction by this referee: no.** [Prior art and search scope](PRIOR_ART.md) · [PR 468](https://github.com/teorth/optimizationproblems/pull/468) · [PR 501](https://github.com/teorth/optimizationproblems/pull/501) · [Baseline replay](baseline_result.json)

**CONTROLS:** No assumption overrode the controls. A separate per-atom count of the possible integer shifts reproduced the smallest positive slack. Scaling all masses by \(1-10^{-9}\) made that slack negative. Omitting only rectangle 21369 lowered the certified ratio below the printed target. Both controls failed in the expected direction. See `controls_result.json` lines 2–7.

**CONTRADICTING:** No contradictory row was discarded. The positive run includes all 3,537 atoms and 21,380 witnesses, including all 21,380 corner equalities. The uncovered area and the rounded finite display are reported above. See `candidate_result.json` lines 3–4, 10, 26, and 39–43.

**LABELS:** No result label supplied the arithmetic verdict. I derived mass, containment, union area, the periodic fraction and the finite bound from the rational inputs. The table's strict finite improvement is resolved by the positive numerator in `candidate_result.json` line 41. This is a deterministic certificate for a fixed configuration. It has no statistical selection target, predictive score or holdout.

**Procedural caveat.** During input identification, a checksum wildcard also read the bytes of three out-of-scope JSON files in the producer's certificate directory. Only filenames and hashes were displayed. No JSON fields from those three files entered the checker or report. No producer or previous referee code was read or executed, and no previous referee report was opened. This is a deviation from the permitted input list. The independently reproducible mathematical conclusion is unconditional. See `STATUS.md` line 4 and the checker's explicit inputs in `referee_check.py` lines 96–103.

VERDICT: HOLDS WITH CAVEATS
