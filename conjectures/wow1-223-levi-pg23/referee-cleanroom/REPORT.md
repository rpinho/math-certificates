# Clean-room referee report: Written on the Wall conjecture 223 and the Levi graph of PG(2,3)

Referee: Claude Opus 5.5 (claude-opus-5-5), a separate clean-room session from a different model family than the producer (GPT-6.2 Astra via Codex). I did not read or run any producer or earlier-referee code. My inputs were the source statement (SOURCE.md), the instance claim (STATEMENT.md) and the July 2004 Written on the Wall PDF with its page images. Everything in this folder was written in this session.

**Verdict: COUNTEREXAMPLE.** The point-line incidence graph of PG(2,3) is a graph of girth at least 5 for which the second smallest Laplacian eigenvalue, 4 − √3, exceeds n / independence = 26/13 = 2. Conjecture 223 is false.

## 1. The statement and its definitions

I read these on the page images of the PDF, not only in the OCR text.

- Printed page 74, dated August 3, 88, under the heading "Conjectures for graphs of girth ≥ 5.": "223. 2-nd smallest eigenvalue of Laplacian ≤ n / independence." The item carries no later annotation. Item 223 does not appear anywhere else in the OCR of the 216 pages.
- Printed page 52 defines the Laplacian: the matrix indexed by the vertices, with the degree of v on the diagonal, −1 for adjacent vertices and 0 otherwise. This is L = D − A.
- Printed page 1: "G always denotes a graph, n the number of its vertices and eigenvalues (unless it is explicitly stated) denote eigenvalues of the adjacency matrix of G." Item 223 states explicitly that it means the eigenvalues of the Laplacian, so the adjacency default does not apply. The same page says that conjectures from 747 on are about connected graphs. Item 223 comes before that, and the graph here is connected anyway, since 0 is a simple Laplacian eigenvalue.
- "Independence" is the independence number α(G) throughout the list, for example item 69, "Residue is not more than the independence number".
- "2-nd smallest eigenvalue" is the second entry of the Laplacian spectrum in increasing order. The smallest is always 0. Here the answer is the same whether eigenvalues are counted with multiplicity or as distinct values, because the spectrum is 0 (once), 4 − √3 (12 times), 4 + √3 (12 times) and 8 (once).
- The hypothesis is girth ≥ 5: no cycles of length 3 or 4.

## 2. What the checker establishes

`checker.py` reads the published certificate `../certificate/levi-pg23.edges` (52 lines "u v", vertices 0–12 are points and 13–25 are lines) and `../certificate/levi-pg23.witness.json`. Every decision uses Python integers and `fractions.Fraction`. Nothing in it uses floating point.

| Property | How it is checked | Result |
| --- | --- | --- |
| Simple graph, n = 26, 52 edges, 4-regular | direct count; no loops or repeated pairs | pass |
| Girth = 6 | BFS from all 26 roots; and separately: bipartite, no two vertices with two common neighbours, explicit 6-cycle 0–17–1–13–4–14 | pass |
| It is the Levi graph of PG(2,3) | equals the incidence graph rebuilt in the checker from the 1-dimensional subspaces of F₃³ (p on l iff p·l ≡ 0 mod 3); and satisfies the projective-plane axioms (two points share exactly one line, two lines exactly one point, a quadrangle exists, 4 points per line) | pass |
| α ≥ 13 | the 13 points form an independent set; all 78 pairs checked | pass |
| α ≤ 13 | an explicit perfect matching of 13 edges, each checked to be an edge, pairwise disjoint and covering all 26 vertices; an independent set contains at most one end of each matching edge | pass |
| det(xI − L) | Faddeev–LeVerrier over the integers (each division asserted exact), cross-checked against fraction-free Bareiss determinants of tI − L at t = 0, …, 26 (27 points determine a degree-26 polynomial) | x(x − 8)(x² − 8x + 13)¹² |
| λ₂ = 4 − √3 | discriminant of x² − 8x + 13 is 12 = 2²·3; root order 0 < 4 − √3 < 4 + √3 < 8 because 3 < 16; multiplicities 1 + 12 + 12 + 1 = 26 | pass |
| λ₂ > n/α = 2 | 4 − √3 > 2 ⇔ 2 > √3 ⇔ 4 > 3 | pass |
| Second route to λ₂ > 2 | Descartes' rule of signs on p(x + 2) is exact because L is symmetric and p is real-rooted: 25 sign variations, so exactly one eigenvalue (the 0) is ≤ 2 | pass |

Output: `logs/checker.out`, ending in `VERDICT: COUNTEREXAMPLE`, exit 0. Runtime under a second, peak resident memory about 20 MB.

## 3. Controls

**Positive controls (the bound should hold).** Three girth ≥ 5 graphs, built in the checker independently of PG(2,3), with α by exhaustive search and the same exact characteristic-polynomial route:

| Graph | n | girth | α | n/α | Laplacian polynomial | λ₂ | eigenvalues ≤ n/α |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C5 | 5 | 5 | 2 | 5/2 | x(x² − 5x + 5)² | (5 − √5)/2 | 3 |
| Petersen | 10 | 5 | 4 | 5/2 | x(x − 2)⁵(x − 5)⁴ | 2 | 6 |
| Heawood (LCF [5,−5]⁷) | 14 | 6 | 7 | 2 | x(x − 6)(x² − 6x + 7)⁶ | 3 − √2 | 7 |

All three satisfy λ₂ ≤ n/α, as the conjecture says. Heawood is the Levi graph of the projective plane of order 2, where q + 1 − √q = 3 − √2 < 2, so the family switches from satisfying to violating the bound between q = 2 and q = 3.

**Negative controls (the checker must refuse).** `negative_controls.py` runs the checker on six corrupted copies of the certificate. Each one exits 1 without the COUNTEREXAMPLE line, and the unmodified certificate still passes (`logs/negative_controls.out`):
one edge deleted; one edge rewired; a 2-switch that keeps the graph bipartite and 4-regular but destroys the plane (girth drops to 4); a duplicated edge; an "independent set" containing an edge; a "matching" containing a non-edge.

**Float cross-check (not part of the verdict).** Outside this packet, numpy's `eigvalsh` gave 0, 2.26794919 (twice, of 12), …, 5.73205081, 8, and networkx gave girth 6 and α = 26 − 13 = 13 by König's theorem. Both agree with the exact results.

## 4. Rubric

- CONTROLS: No assumption overrode the controls. The verdict line is printed only if every check passes, including the three positive controls (`logs/checker.out`: 35 CHECK lines, 0 FAIL). The six corrupted certificates all fail (`logs/negative_controls.out`: 7 OK lines, `NEGATIVE CONTROLS: PASS`).
- CONTRADICTING: Nothing was dropped. The only data that could contradict the claim would be a failed check or a disagreement between the two polynomial routes, or between the exact and float spectra. There are none: 0 FAIL lines, Faddeev–LeVerrier equals Bareiss at all 27 points, and numpy's λ₂ = 2.26794919 matches 4 − √3 = 2.2679491924.
- LABELS: The label "Levi graph of PG(2,3)" was not trusted. The checker rebuilds the incidence graph from F₃³ and requires equality with the certificate edge set (52 edges), and it verifies the projective-plane axioms on the certificate itself. Since PG(2,3) is the only projective plane of order 3, those axioms identify the graph. The verdict does not depend on the label anyway: girth, α and the spectrum are computed from the 52 certificate edges.

## 5. Scope and limits

- This certifies one instance. The general family in STATEMENT.md (every projective plane of order q ≥ 3) follows from the standard Levi-graph spectrum ±(q + 1), ±√q. I did not certify it here.
- The verdict rests on the reading of #223 in section 1. Under either convention for "2-nd smallest" the answer is the same.
- I did not assess priority or novelty. No human mathematician has checked this report.

## 6. Reproduce

From the packet root, with Python 3.8 or later and the standard library only:

```sh
python3 -IB referee-cleanroom/checker.py            # prints VERDICT: COUNTEREXAMPLE, exit 0
python3 -IB referee-cleanroom/negative_controls.py  # prints NEGATIVE CONTROLS: PASS, exit 0
python3 -IB referee-cleanroom/make_certificate.py   # regenerates certificate/ byte for byte
```
