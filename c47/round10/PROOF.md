# Certificate argument

This is the finite-periodic rectangle construction of **[Tomar, v5, Section 6, Lemma 6.2](https://doi.org/10.5281/zenodo.23716077), following Lin**, applied to the rational atoms supplied here. The smoothing step follows Aldaz (2000, Lemma 1.1), as Tomar notes. It is the same argument as in my round 9; only the certificate and the numbers below change.

Let C=[0,Px)×[0,Py) be the half-open fundamental cell, with rational positive periods. Put every supplied atom in this cell and extend the positive atomic measure periodically. Each atom belongs to exactly one cell, including atoms on the left or bottom boundary, so m(C) is exactly the sum of the supplied masses. Write Cbar=[0,Px]×[0,Py] for its closure. A witness gives a box B=[a,b]×[c,d], radius r>0 and rectangle R=[u,v]×[s,t] inside Cbar. The verifier counts every periodic translate of each atom in B and sums its rational mass m(B). It checks

    m(B) > 4r²,
    u >= b-r, v <= a+r, s >= d-r, t <= c+r.

For every x in R, the closed centred square Q(x,r) contains B. Its average atomic mass is therefore greater than 1. If U is the finite union of all witness rectangles, exact slab integration and interval merging give its area A. The periodic candidate ratio is q=A/m(C). Shared edges of adjacent closed witness rectangles have Lebesgue area zero and do not change A. Atomic mass is always counted in the half-open cell C.

For an actual L1 function, retain the atoms p_j+(kPx,lPy), for 0<=k,l<N, from an N×N block of half-open cells. These are exactly N² copies of each base atom, so their total mass is N²m(C). Let Rmax be the largest witness radius and choose an integer h with h·min(Px,Py)>Rmax. Every atom needed for a witness in an inner cell, at least h cell layers from the block boundary, is retained. For a positive rational epsilon define

    f(z) = sum_{k,l=0}^{N-1} sum_j m_j/(4 epsilon²)
           · 1_{Q(p_j+(kPx,lPy),epsilon)}(z).

Keep each smeared square in full, including any part outside the block. This is a finite nonnegative bounded compactly supported function. Each summand integrates to m_j, so ||f||_1=N²m(C).

Write delta=min_B(m(B)-4r_B²)>0. Taking epsilon<=1/2 and

    4(2Rmax+1)epsilon < delta

ensures 4(r_B+epsilon)² < m(B) for every witness. For x in a translated R, Q(x,r_B+epsilon) contains all smeared masses belonging to B. Thus Mf(x)>1 on the translated witness union in each inner cell. There are (N-2h)² inner cells, so the finite ratio is at least

    q ((N-2h)/N)².

finite_instance.py supplies exact h, N and epsilon and checks that this expression exceeds its stated rational claim. Letting N increase proves C47 ≥ q itself. The seven rejection controls test the exact verifier on altered data; they are not hypotheses of this argument.

Completeness of the witness family is not needed for soundness: every listed rational witness is checked on its own. Points of {Mμ > 1} that no witness covers only make the certified ratio smaller than it could be.

How the witnesses were found does not enter the proof. The producer added witnesses at uncovered sample points and moved atom positions and periods with a floating-point search, then wrote every witness in exact rationals. verify_exact.py recomputes each box mass and containment from the certificate alone.

## Final exact instance

The half-open cell [0,Px) × [0,Py) has Px=4110107970527761/1250000000000000, Py=6865738785201227/2500000000000000, and mass 5286045847623581/1000000000000000, the sum of the 3,537 positive base masses (unchanged from Weill's certificate). Its exact witness-union area is 71490162176050455516978144942234743464163519001788796704943829/7922816251426433759354395033600000000000000000000000000000000, so q=71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000. The minimum strict witness mass slack is 804805843850065835299/40564819207303340847894502572032000000000000000. The largest witness radius is 51370630146006387565/18446744073709551616, so h=2 is needed (Py is smaller than Rmax). The finite instance uses h=2, N=188,354,898,718,809 and epsilon=804805843850065835299/4263923838306571196752659241500672000000000000000, with finite ratio 101451883229446825116877689420081259201893224773122841314892539437357059053790090147528309/59432546691394460530032609331082846840789946219662930717655254461877059584000000000000000 > 8535044254139/5000000000000 = 1.7070088508278. All values are in certificates/finite_pinho.json and release_validation/finite.json. Letting N increase proves C47 ≥ q.
