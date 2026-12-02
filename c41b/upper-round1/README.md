# A candidate upper bound for the ambidextrous moving sofa

C41b is the supremum of the areas of connected sofas that can move continuously through both turns of a unit-width Z corridor whose corners are sufficiently far apart. The candidate upper bound is **1727/1000 = 1.727*** (rigorous finite comparison, referee/geometry.c). It improves Will Kirschenman's 433/250 = 1.732* by exactly **1/200**. [Tao's definition and table](https://teorth.github.io/optimizationproblems/constants/41b.html)

Kirschenman supplied the relaxation, branch-and-bound engine and both reference verifiers. This round changes the angles to arcsin(705/1217) and arccos(705/1217), adjusts the horizontal ranges, and supplies the resulting tree. The referee checks the geometric reduction, including a repair to the middle-strip crossing argument. The analytic method remains unrefereed. The asterisk stays. [Proof](PROOF.md) · [Credits](CREDITS.md)

In its rigorous traversal of all 2633672 leaves, referee/geometry.c returned a largest rational with decimal prefix 1.7269999971851. This is an upper estimate for a box of placements. The tree and strip reductions together give the bound for every admissible motion. [Referee verdict](referee/REFEREE.md) · [Replay evidence](referee/README.md)

[Certificate header](certificates/cert.json) · [Compressed tree](certificates/tree.bin.gz) · [Reproduction commands](REPRODUCE.md) · [Prior art and variant definitions](PRIOR_ART.md)
