# From a finite tree to an area bound

Let T = 1727/1000. The claim concerns a compact connected sofa moving continuously through the two turns of a sufficiently far-separated, unit-width Z. A feasible sofa of area greater than T would have to fit inside at least one of the corridor intersections covered by the tree. Every such intersection has area strictly below T. Taking the supremum over feasible sofas therefore gives C41b ≤ T. The largest upper estimate returned for an individual leaf is a finite certificate quantity. It need not equal the area of a feasible sofa or the supremum of the relaxation.

## The four corridor placements

The method is Will Kirschenman's [Kir2026], unchanged and unrefereed. The opening **Theorem** in his paper states his particular value 433/250. His **Proposition (unrestricted continuous motions)** in §2 is unnumbered. The implication used here is the **Conclusion of §1–§3**, followed by **§5, Branch and bound**. The producer changed the complementary angle pair, the three horizontal ranges and the bisection tree. [Kirschenman's proof](https://github.com/willk30/optimization-certificates/blob/621a2b015a687491d4b30f5d428d61a380baf2cf/c41b-upper/PROOF.md)

Put α = arcsin(705/1217), β = arccos(705/1217), s = 705/1217 and c = 992/1217. Both angles are exact because 705² + 992² = 1217². In §2 **Lemma 1 (two strips)** bounds the intersection of two unit strips by the reciprocal of the absolute sine of their angle. The tight strip inequality has margin T − 1/s = 107/141000. The other margin is T − 1/c = 62023/124000. In particular T exceeds √2. The §2 horizontal-slice calculation excludes lifted angles −π/4 and 3π/4 for a sofa of area greater than T. At a pose wholly inside the middle strip the angle must exceed β and lie below π−β. At exit it must lie below α. Continuity then forces both test angles on each of the two turn segments.

The referee identifies the gap in the printed Proposition in §(a):

> A midpoint more than diam(S) from *both* corners needs a clear gap exceeding twice the diameter. The table's “sufficiently far apart” permits that choice.

The referee also repairs the argument for a clear gap larger than one diameter. Let a be the top of the entry arm and b the bottom of the exit arm, with b−a greater than the sofa diameter. When its highest point first reaches b, its lowest point exceeds a and the entire sofa is inside the middle strip. Until then it is in the first L. When its lowest point last reaches a, its highest point is below b and it is again inside the middle strip. From there it is in the second L. These two segments suffice even if the sofa backs up. In the entry frame the same sofa must therefore fit inside the entry strip and four translated L corridors, in the order L(α), R(β), L(β), R(α). Each translation can differ. [Referee §(a)](referee/REFEREE.md)

## Which placements the root covers

Anchor the first corner at horizontal position zero. In §3 **Lemma 2 (heights)** restricts the L heights to [−1697/1217, 1] and the R heights to [0, 2914/1217]. Outside these ranges the intersection is empty or the connected sofa occupies one arm, whose strip bound is at most T.

For **Lemma 3 (horizontal positions)**, let A = (1+s+c)c/s and B = (1+s+c)s/c. The left and right offsets of the first two corridors are (A,B), and those of the last two are (B,A). For a corner x with offsets (L,R), the width of overlap with the first span [−A,B] can exceed T only if T−R−A < x < B+L−T. The overlap lies in a unit-height strip, so the width also bounds its area.

| Corner | Interval needed, including endpoints | Interval supplied |
|---|---|---|
| Second | [−20063/6000, 20063/6000] | [−17/5, 17/5] |
| Third and fourth, each | [−18296323/3651000, 510029/304250] | [−51/10, 17/10] |

## What each leaf establishes

Section 4 uses **Lemma 4 (fattening)** to enclose every placement in a box. **Lemma 5 (arm pieces)** splits the four corridors into sixteen convex arm intersections with disjoint interiors. For each piece with positive centre area, **Lemma 6 (Brunn–Minkowski tangent bound)** bounds the area using its centre value and edge contributions. **Lemma 7 (joint bound)** sums the chosen linear contributions before maximizing over the box. Pieces omitted from that sum use their own fattened enclosures. The upstream programs may use floating point to choose a subset. They evaluate the resulting inequality in exact rational arithmetic. The referee's kernel chooses its subsets in exact arithmetic too.

Each internal opcode bisects a named coordinate at its exact midpoint and gives both children. The full preorder exhausts the root. On the archived referee traversal the fattened union closed 552357 leaves and the arm calculation closed 2081315. The largest returned rational has decimal prefix 1.7269999971851 at one-based leaf 958147. Its exact numerator and denominator appear in the [referee result](referee/REFEREE.md). The strict comparison uses that fraction. There is no extrapolation or statistical holdout.

The bound holds if Kirschenman's continuous-motion and box inequalities hold with the referee's crossing argument, the new angles satisfy the strip inequalities and the new root covers all potentially violating placements, and the certificate decoding and exact rational computations correctly cover and close every leaf. The asterisk records the outstanding third-party review of the claim. [Checker front end](referee/check.py) · [Geometry kernel](referee/geometry.c)
