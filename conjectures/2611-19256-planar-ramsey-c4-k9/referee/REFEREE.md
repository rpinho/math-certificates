# Referee report: PR(C4,K9) = 26 and the derived cases of Zhou's Conjecture 1.1

Producer: job math_c4planar_1129 (GPT-6.2 Sol), files in `../c4planar/`. Referee: claude-opus-5-5 (Anthropic), working in this directory, 2026-11-29. This is AI work, and no human has checked the producer's claims or this report.

**Overall verdict.** PR(C4,K9) = 26 is established as a computer-assisted result. I rebuilt every catalog layer with my own code, and they agree byte for byte with the producer's catalogs. Three implementations (two by the producer, one by me) all find the order-26 class with α ≤ 8 empty. The result rests on three outside inputs: Dowden's published edge bound, nauty's planarity routine (all three implementations share it, and I cross-checked it against networkx), and nauty canonical labelling.

As far as I could search, the value has not been published before. It settles the t = 9 case of the 2008 Sun–Yang–Lin–Song formula, which Zhou's Proposition 1.4 shows is equivalent to Conjecture 1.1. The value 26 is the one that formula predicted, so this confirms a conjectured value rather than finding a surprise.

The deductions at orders 27–28, 30–32, 34–35 and 38 all hold. For order 30 I replaced the producer's appeal to Zhou's unrefereed Theorem 1.2 with a direct computation. For orders 34 and 38 I replaced the appeal to Zhou–Chen Corollary 1 with a short argument that needs only Dowden's bound.

## Item 1. Lower bound (25-vertex graph, α = 8): HOLDS

- Input: `witness/ramsey-lower-25.json`, a copy of `../c4planar/certificates/ramsey-lower-25.json`. It is the 16-vertex Kelly et al. Figure 1 graph P plus three disjoint triangles.
- My checker is `src/check_witness.py`, written from scratch. It uses networkx only for the second planarity test and the second α computation. The result is in `logs/witness-referee.log:2`:
  - n = 25, m = 35, 4 components.
  - The rotation agrees with the edge list. Its face tracing gives F = 18, and V − E + F = 8 = 2 × 4 components, so the embedding is genus 0.
  - networkx's LR test also says planar.
  - No vertex pair has two common neighbours, so the graph has no C4.
  - α = 8 by my branch-and-bound. The same 8 comes from a networkx maximum clique of the complement (`logs/witness-referee.log:4`).
- The same checker accepts the order-16, 22, 28, 32 and 35 witnesses (lines 1, 6, 3, 7, 8). The order-35 witness has n = 35, m = 55, α = 11.
- This lower bound is not new. It is the construction in the proof of Zhou's Proposition 1.4 (q copies of P plus r triangles), and that construction gives the lower bounds 26, 29, 33 and 36 for K9 through K12.

## Item 2. Order-26 reduction: HOLDS WITH CAVEATS

I re-derived the argument independently (producer's version: `../c4planar/SEARCH.md:11-20` and `:40`).

1. **Minimum degree at most 3 for n < 30, connected or not.** Dowden (JGT 2016, arXiv 1512.04385) proves ex_P(n,C4) ≤ 15(n−2)/7 for n ≥ 4. A component with minimum degree ≥ 4 has 2n_c ≤ m_c ≤ 15(n_c−2)/7, so n_c ≥ 30. Disconnected graphs are therefore covered too. Producer: `SEARCH.md:11`.
2. **Minimum degree exactly 3 at order 26.** A vertex of degree ≤ 2 leaves at least 23 vertices outside its closed neighbourhood. S(23,7) = ∅, so it would give α ≥ 9. I recomputed S(23,7) = ∅ myself (`logs/S23-7-d3.log`, and see item 3), so this step does not rely on the 2014 paper.
3. **Core.** With deg v = 3, the core H = G − N[v] has order 22 and α(H) ≤ 7, so H is in S(22,7). Every vertex of H has at most one neighbour in N(v), otherwise there is a C4 through v. So δ(H) ≥ 2, and every core vertex of H-degree 2 must attach to an arm.
4. **Constraints between arms and attachments.** Edges inside N(v) form a matching, so for degree 3 there is either no edge or one edge. Attachment sets are pairwise disjoint. Two attachments of the same arm share no H-neighbour. Adjacent arms have no H-edge between their attachment sets. I listed every 4-cycle through a new vertex, and each one is excluded by exactly these conditions, so the list is complete.
5. **Independence.** A maximum independent set meets {v} ∪ N(v) in either {v} or an independent set J of arms. The core cap handles |J| ≤ 1, so only pairs and the triple need checking. My code does not rely on this step: it recomputes α(G) exactly on every final graph.
6. **Planarity.** Contracting the three arm edges gives H plus an apex joined to the union of the attachment sets. This contraction is a minor of G, so requiring it to be planar is a necessary condition. The final planarity test is on the full graph.

Cases a reconstruction could miss, and how each is handled:

- **Disconnected G or H.** The catalogs include disconnected classes: 149 of the 15,459 graphs in S(22,7) are disconnected (`../c4planar/logs/glue-26.log`). The base layers come from `geng -f` without `-c`.
- **Empty arms.** These occur only when the arms are matched and the degree is ≤ 2. My code allows them, and the producer's symmetry breaking keeps one representative.
- **Core vertices of degree below d − 1.** These cores are correctly ineligible.
- **Symmetric arm labellings.** My code applies no symmetry breaking at all and relies on canonical deduplication.
- **Planarity filter order.** Only necessary conditions are applied before the final test.

I found no missed case.

Caveats:

- (a) The step to minimum degree ≤ 3 needs Dowden's bound. It is peer reviewed. I did not re-prove it.
- (b) Planarity decisions come from nauty's Boyer–Myrvold-style `planarity.c` in all three implementations. Cross-checks against networkx's LR test:
  - all 261,080 connected 9-vertex graphs agree (`logs/planarg-control-referee.log:3`);
  - all 79,684 order-23 candidates are nonplanar in both (`logs/lr-S23.log`);
  - an 87,606-row sample of order-26 candidates (described below) is nonplanar in both (`logs/S26-subset.log:2`).
- (c) Deduplication uses nauty canonical labelling (`labelg`). A labelling bug could only merge non-isomorphic graphs. My order-14 direct enumeration, which uses geng and no reconstruction, matches the reconstruction exactly (`logs/direct14-compare.log`).

## Item 3. Two implementations and controls: HOLDS WITH CAVEATS

**How independent the producer's two implementations are.** `glue.c` (union first, then arm assignment) and `verify_glue.c` (per-arm sets, then joining) do enumerate differently and compute α differently. However:

- Both include nauty's `planarg.c` and call the same `isplanar` (`../c4planar/planar_fast.h:1-3`, `../c4planar/verify_glue.c:8-9`).
- Both use nauty `densenauty` for canonical form.
- Both prune with the same apex-planarity test and the same edge bound.
- The same agent wrote both in the same session.
- Their intermediate counts are identical (assignments 2,417,923 and 30,388 in `logs/glue/n18-a6-d2.log` and `logs/reference-18.log:5`; 30,388 in `logs/reference-22.log:2`). That is what two programs enumerating the same set of labelled assignments should produce, which is consistent but means the second run is not an independent search.

They are independent in enumeration and independence-number code, not in planarity or labelling code. The producer's REPORT calls the second one "independent" without this qualification (`../c4planar/REPORT.md:18`).

**My replay.** `src/rglue.c` is written from scratch. It assigns each core vertex to "none" or one arm by depth-first search. It prunes only with the C4 conditions, forced attachment, and monotone α bounds on decided vertices. Each output is re-checked with an exact C4 test and exact α on the full graph. It does no planarity test of its own; output is piped through `planarg | labelg | sort -u`. Two variants:

- `src/rglue_e.c` adds Dowden's edge budget.
- `src/rglue_a.c` adds the apex-planarity prune by calling nauty `planarity.c` directly.

Both variants give output byte-identical to the unpruned code on S(19,6) d=3 (54 graphs; `logs/S19-6-d3e.log`, `logs/S19-6-d3a.log`). The layers built with rglue_a are S(18,6) d=3, S(22,7) and order 26.

| Layer | Referee count | Referee SHA-256 (prefix) | Producer | Match |
|---|---:|---|---|---|
| S(10,4) direct | 560 | 2ee17a9646514e02 | 560, same hash | yes |
| S(11,4) direct | 403 | e08f53df08db8142 | 403 | yes |
| S(12,4) direct | 89 | 2c4eec8809275a03 | 89 | yes |
| S(13,4) direct | 0 | empty | 0 | yes (PR(C4,K5)=13) |
| S(14,5) | 22,858 | 6b4e3a72bd38cb77 | 22,858 | yes |
| S(14,5) direct geng, no reconstruction | 22,858 | 6b4e3a72bd38cb77 | n/a | identical to the reconstruction |
| S(15,5) | 3,266 | f0df9b57498a4d2c | 3,266 | yes |
| S(15,5) direct geng, no reconstruction | 3,266 | f0df9b57498a4d2c | n/a | identical to the reconstruction (`logs/direct15-compare.log`) |
| S(16,5) | 2 | 49b0403fa9b4043b | 2 | yes |
| S(18,6) | 247,732 | 91348d893ba52209 | 247,732 | yes |
| S(19,6) | 147 | 238a77d4fa186bb2 | 147 | yes |
| S(20,6) | 0 | empty | published | yes (PR(C4,K7)=20) |
| S(22,7) | 15,459 | 2ba35d78d947c551 | `certificates/cores-22-a7.g6` | byte-identical (`cmp`) |
| S(23,7) | 0 | empty | 0 | yes (PR(C4,K8)=23) |
| S(26,8) | 0 | empty | 0 | yes |

Sources: `logs/catalog-sha256.log`; producer hashes in `../c4planar/logs/glue-26.log` and `glue-26-resume.log`.

**Order 26 on my own S(22,7) catalog.**

- rglue_a explored 20,206,288 search nodes and reached 0 leaves (`logs/S26-8-d3a.log`). No assignment satisfies the C4, α, degree, edge and apex conditions together.
- The fully unpruned rglue (no planarity or edge pruning) is too slow to run on all 15,459 cores. A full run produced 8.67M C4-free, α ≤ 8 rows in 10 minutes and was stopped. I lost its partial output to a shell error and drew no conclusion from it.
- On a fixed subset of every 100th core (155 cores), the unpruned code emitted 1,752,120 C4-free graphs with α ≤ 8 and δ ≥ 3. planarg found 0 planar, and networkx found 0 planar in a 1-in-20 sample of 87,606 (`logs/S26-subset.log`).
- So at order 26 the α and C4 constraints alone admit many graphs, and planarity is what rules them all out.

**Controls.**

- plantri 5.8 gives 50, 233 and 1,249 triangulations at n = 9, 10, 11 (`logs/plantri-control-referee.log`).
- `geng -c | planarg` gives 5,974 at n = 8 and 71,885 at n = 9 (`logs/planarg-control-referee.log`).
- PR(C4,K5) = 13, PR(C4,K7) = 20 and PR(C4,K8) = 23 were reproduced as empty layers (table above).
- Direct order 15 (`geng -f 15` in 2 residues → planarg → afilter) scored 59,501,472 planar C4-free graphs, including disconnected ones. 3,266 have α = 5, the same set as the reconstructed S(15,5) (`logs/direct15-0.log`, `logs/direct15-1.log`, `logs/direct15-compare.log`).

## Item 4. Prior art: HOLDS WITH CAVEATS (no earlier determination found)

These sources were checked on 2026-11-29 through arXiv, OpenAlex, Crossref and Semantic Scholar citations, and the DS1 PDF. WebSearch, WebFetch and Google Scholar were not available.

- **Radziszowski, "Small Ramsey Numbers", EJC DS1 revision 18 (24 Apr 2026).** §9.1 "Exclusions" lists planar Ramsey numbers as out of scope. No PR(C4,K_k) entries appear. Its only C4/K9 entry is the ordinary R(C4,K9) of Lange–Livinsky–Radziszowski.
- **Works citing Chen–Cheng–Zhang–Zhou 2014** (DAM, doi:10.1016/j.dam.2014.02.002): only Chen & Hu 2019 (K_k versus trees) and Zhou arXiv 2611.19256.
- **Works citing Sun–Yang–Lin–Song 2008:** only those two and Chen et al. 2014.
- **Zhou arXiv 2611.19256v1 (14 Nov 2026, the only version).** It says "The established cases t≤8 imply that any counterexample has independence number at least eight and order at least twenty-six", and that the conjecture "remains open" (`papers/zhou.txt`).
- **Keyword searches** for "planar Ramsey" C4, "PR(C4,K9)" and "C4-free planar independence": nothing.

Caveats:

- I could not read the full texts of Sun et al. 2008, Chen et al. 2014 or Dudek–Ruciński.
- Chinese-language venues not indexed by OpenAlex or Crossref were not searched.
- The "prior interval 26–27" in the job spec is partly the producer's own derivation. The upper bound 27 (PR(C4,K8)=23 plus Dowden) is correct and easy, but I found it printed nowhere. The producer cites the printed upper bound as 29 (Dudek–Ruciński; `../c4planar/PRIOR_ART.md:16`), which I did not verify.

## Item 5. Derived claims: HOLDS (orders 30, 34 and 38 now proved without the producer's weakest citations)

- **Orders 27 and 28.** ⌈5n/16⌉ = 9, and any 26-vertex induced subgraph has α ≥ 9. HOLDS. Order 29 is not claimed and stays open.
- **Order 30** (`../c4planar/SEARCH.md:88`). If δ ≤ 3, the 26-vertex core gives α ≥ 10. Otherwise Dowden's bound forces a connected 4-regular graph with 60 edges and 32 faces, all 20 triangles are faces, and every edge lies in exactly one triangle. I checked each step.
  - The producer then cites Zhou's Theorem 1.2, a 15-day-old, unrefereed, AI-assisted preprint. I removed that dependency.
  - Such a G is the line graph of a simple, connected, cubic root R with 20 vertices. R is planar because its line graph is planar. R has girth ≥ 5: a triangle in R would make two triangles of G share an edge, and a 4-cycle in R gives a C4 in G.
  - `geng -c -d3 -D3 -tf 20` gives 5,783 cubic graphs of girth ≥ 5 on 20 vertices. Exactly 1 is planar, the dodecahedron, and its matching number is 10. So α(G) = 10, and G is the icosidodecahedron graph (`logs/root20.log`). HOLDS.
- **Orders 31 and 32.** These follow from 30 by monotonicity (⌈5·32/16⌉ = 10). HOLDS.
- **Orders 34 and 38.** The producer cites Zhou–Chen, Ars Combin. 131 (2017), Corollary 1 (p. 33): "If 31 ≤ n ≤ 38 and n ≠ 36, then δ(n,C4) = 3." I read the scanned page (`papers/zc-03.png`). The corollary is stated "based on Theorem 1" with no separate proof, so I re-derived the two cases needed from Dowden's bound alone.
  - **n = 34.** δ ≥ 4 forces m = 68, a connected 4-regular graph with f = 36. Faces of length 4 would be C4s, so every face is a triangle or has length ≥ 5. Then 136 ≥ 3t + 5(36 − t) gives t ≥ 22, and edge-disjoint triangles give 3t ≤ 68, so t = 22. That leaves exactly 2 edges on no triangular face. At every vertex, triangular-face edges come in pairs, so the remaining edges form an even-degree subgraph with 2 edges, which is impossible.
  - **n = 38.** m ≤ 77. If m = 77, the face count gives t ≥ 26 while 3t ≤ 77 gives t ≤ 25, a contradiction. If m = 76 (4-regular), then t is 24 or 25. t = 25 leaves an even-degree subgraph with 1 edge, which is impossible. t = 24 leaves an even-degree subgraph with 4 edges, which must be a C4, which is forbidden.
  - So δ ≤ 3 at both orders. With the core argument this gives α ≥ 11 at 34 and α ≥ 12 at 38. HOLDS.
- **Order 35.** Follows from 34 by monotonicity. HOLDS.
- **Planar Ramsey intervals.** PR(C4,K10) ∈ [29,30], PR(C4,K11) ∈ [33,34], PR(C4,K12) ∈ [36,38]. The lower-bound witnesses at orders 28, 32 and 35 pass my checker (`logs/witness-referee.log:3,7,8`). The lower bounds follow from Zhou's Prop. 1.4 construction and are not new. The upper bounds are new consequences of the order-26 result relative to the sources I found, but I did not check them against Dudek–Ruciński's table.

## Rubric

- **CONTROLS:** I reproduced S(14,5) = 22,858 twice: by direct `geng -f 14 | planarg | afilter 5` with no reconstruction, and by my reconstruction. Both give SHA-256 6b4e3a72…, the producer's hash (`logs/direct14-compare.log`). I also reproduced S(18,6) = 247,732 and S(22,7) = 15,459 byte for byte, and the empty layers for PR(C4,K5), PR(C4,K7) and PR(C4,K8). No assumption overrode a control.
- **CONTRADICTING:** I disagree with the producer in four places, none of which changes the conclusion.
  - (i) Its second implementation is not independent in planarity code, canonical labelling or pruning, and its intermediate counts are identical to the first.
  - (ii) The order-30 step leaned on an unrefereed preprint theorem. My direct computation replaces it.
  - (iii) The "26–27" prior interval is partly the producer's own derivation and not a printed result.
  - (iv) "New" should say it confirms the 2008 conjectured value 26.
  - I found no data contradicting PR(C4,K9) = 26.
- **LABELS:** Every verdict was checked against raw files, not the producer's summaries:
  - Item 1: `witness/ramsey-lower-25.json` → `logs/witness-referee.log:2,4`.
  - Item 2: `../c4planar/SEARCH.md:11-20,40` against my rebuild in `logs/catalog-sha256.log`.
  - Item 3: `../c4planar/planar_fast.h:1-3`, `verify_glue.c:8-9`, `logs/reference-18.log`, plus my `logs/S26-8-d3a.log` and `logs/S26-subset.log`.
  - Item 4: DS1 rev. 18 §9.1 and Zhou v1 §1 (`papers/zhou.txt`).
  - Item 5: `../c4planar/SEARCH.md:88,90`, `papers/zc-03.png`, `logs/root20.log`.
