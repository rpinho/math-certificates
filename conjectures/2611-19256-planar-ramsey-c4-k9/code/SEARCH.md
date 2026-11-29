# Exact search for Conjecture 1.1

The input class is finite simple undirected planar graphs. Two distinct vertices with two distinct common neighbors would give a 4-cycle, whether or not the cycle has chords. The pass line is the integer comparison $16\alpha(G) \geq 5|V(G)|$. The empty graph passes directly.

## Direct enumeration

The standard run streams nauty 2.9.3 `geng -cf` through `planarg` and `scan.c`, one connected isomorphism class at a time. The `-f` option forbids all 4-cycles. The exact independence solver branches on the closed neighborhood of a minimum-degree vertex, because every maximum independent set meets it. When it has degree at most one, a maximum set can be chosen to contain that vertex by exchange. The sum of the inequalities over connected components covers disconnected graphs. The run logs independently count generator output, planar output and scored records. [nauty](https://pallini.di.uniroma1.it/) · [Published planar counts](https://houseofgraphs.org/Planar)

## Exhaustive search with an independence cap

Let $S(n,k)$ be the set of isomorphism classes of $n$-vertex planar $C_4$-free graphs with $\alpha \le k$. The published planar Ramsey cases give the upper orders $U(0),\ldots,U(7)=0,3,6,9,12,16,19,22$ for graphs with the corresponding independence caps. In particular, the previous mathematical range of Conjecture 1.1 is through order 25. For $4\le n<30$, the planar bound $m\le\lfloor15(n-2)/7\rfloor$ gives minimum degree at most three. The bound applies to disconnected graphs as well. [Zhou, §1.2](https://arxiv.org/html/2611.19256v1#S1.SS2) · [Chen et al.](https://www.sciencedirect.com/science/article/pii/S0166218X14000894) · [Kelly et al., Lemma 4.1](https://doi.org/10.1002/jgt.70020)

For each possible minimum degree $d$, choose a minimum-degree vertex $v$ and put $H=G-N[v]$. Any independent set in $H$ extends by $v$, so $H\in S(n-d-1,k-1)$. If $n-d-1>U(k-1)$, the degree is impossible. The base catalogs through order 13 use unmodified `geng -fl` and `planarg`, followed by exact independence filtering. They include disconnected isomorphism classes. The reconstruction adapts the minimum-degree **Glue** method for the ordinary cycle–complete Ramsey problem. [Radziszowski–Tse](https://repository.rit.edu/article/659/) · [Lange–Livinsky–Radziszowski, §2.2](https://arxiv.org/abs/1310.3017)

- The $d\le3$ neighbors of $v$ form a matching plus isolated vertices. A two-edge path among them would close a 4-cycle through $v$.
- An attachment set $A_i\subseteq V(H)$ records which core vertices meet arm $i$. The sets are pairwise disjoint, or the common neighbor and $v$ would close a 4-cycle. Any two vertices of one set have no common neighbor in $H$. If two arms are adjacent, there is no edge of $H$ between their sets. These conditions exclude every new 4-cycle.
- Every core vertex of degree $d-1$ must attach, and a smaller degree is impossible. Arm degrees and the edge bound give additional necessary size limits.
- Contract the edges from $v$ to its arms. The result consists of $H$ plus a vertex adjacent to the union of the attachments. If this graph is nonplanar, the extension is impossible. This is a necessary condition for every subset of the union as well.
- For each independent set $J$ of at least two arms, require $\alpha(H-\bigcup_{i\in J}A_i)\le k-|J|$. The core cap already handles independent sets containing the center or at most one arm. For $d\le3$, this requires checking independent pairs and, when all arms are independent, the triple.
- Check final planarity with the nauty planarity code and deduplicate by nauty canonical labeling. Because any actual $G$ gives a core, a neighborhood matching and attachment sets of precisely this form, the procedure retains its isomorphism class. Each recursive call lowers the independence cap.

`glue.c` first enumerates attachment unions, then assigns each member to an arm. It uses a planarity-preserving simplification that repeatedly removes degree-zero and degree-one vertices and suppresses degree-two vertices. `verify_glue.c` independently lists individual attachment sets, assembles them by compatibility, checks independence by ordered subset search, checks the raw graph for $C_4$, and calls the original unsmoothed planarity code. They share the mathematical reduction and nauty, with different reconstruction, independence and planarity call paths.

The independent standard-library checker in `certificates/check.py` takes a raw edge list, rotation system and independent-set witness. It checks that edge and rotation data agree, walks all dart cycles and applies Euler's formula component by component, rejects any pair with two common neighbors, and exhausts independent sets of the next larger size. There is no statistical holdout for these exact decisions and finite completeness arguments.

## Structured searches

The order-16 example $P$ was recovered from the published SVG as an edge list and a rotation system. Both Glue implementations found two isomorphism classes at order 16 with $\alpha=5$. The checker confirmed the 26-edge instance matching the figure and the 27-edge instance in `logs/witness-final.log`. [Kelly et al., Figure 1](https://arxiv.org/html/2305.02414#S1.F1)

- All 1,758 labeled one-, two- and three-vertex clique identifications of two copies of $P$ were tried. Of these, 1,308 passed the graph-class checks and each had $\alpha\ge10$. The other 450 had 4-cycles. Across both kinds of vertex split, 134 of 168 labeled trials passed, with minimum $\alpha=6$ at order 17. All 32 ordinary twin duplications had 4-cycles. The exact retained minima and rejection counts are in `logs/variants.log` and `logs/structured-witnesses.log`.
- Enumerating all 7,077,888 cyclic-order choices for $P$ gave eight spherical rotations and 17 distinct facial vertex sets. Each is avoided by at least three of the 133 maximum independent sets in $P$. In any planar gluing of two vertex-disjoint induced copies, one copy lies inside a single face of the other. A maximum independent set avoiding that face can be combined with five vertices from the interior copy. This rules out a loss below ten for all such order-32 gluings. The same argument gives 11 at order 33 if one extra vertex joins either copy, because that 17-vertex induced graph has an independent 6-set. An isolated extra vertex can be added directly. See `logs/embeddings.log`.
- Figure 1 contains a six-vertex edge replacement. Take two triangles and join a designated vertex in each by a bridge. Attach terminal $x$ to one of the two remaining vertices in each triangle and $y$ to the other. The interior contributes two to an independent set when at most one terminal is selected, and one when both are selected. The replacement is planar with cofacial terminals, is $C_4$-free, and its terminal-to-terminal paths have length at least three. Replacing a set of $r$ edges of a planar skeleton preserves planarity, and the result is $C_4$-free exactly when the replaced edges meet every original 4-cycle. The new independence number is $\alpha+2r$. Selecting both endpoints of a replaced edge costs one interior vertex and removing one endpoint of each such edge leaves an independent set of the original skeleton.
- The edge replacement changes $5n-16\alpha$ by $-2$ per edge. The exact transversal search found zero improving replacements in the eligible connected planar skeleton classes through order 12. The Four Color Theorem leaves orders 4, 7, 8, 11 and 12 as the only orders through 12 where a skeleton can have positive defect after at least one replacement. The tested class sizes were 1, 32, 21, 21,272 and 6,719, respectively. The code branches on the edges of an uncovered 4-cycle. The parameter and counts are in `logs/skeletons.log`.
- Deterministic local edge mutations ran 20,000 proposals apiece at orders 26, 29, 33, 36, 39 and 42. The best exact independence numbers were 9, 10, 11, 12, 13 and 14. The order-49 run reached its pilot time limit with a checked best retained witness of independence number 16. The `local` logs give the actual evaluations for complete orders and the last retained order-49 graph.

These structured searches limit particular constructions. The exhaustive Ramsey coverage comes from the closed-neighborhood reconstruction.

## Order 26

A graph of order 26 with independence number at most eight must have minimum degree three. The edge bound forces a vertex of degree at most three. A vertex of degree at most two would leave at least 23 vertices outside its closed neighborhood, and the published value $\mathrm{PR}(C_4,K_8)=23$ would give an independent 9-set by adding the vertex.

The required catalog sizes are below. Each row includes disconnected classes. The minimum-degree branch lists the degrees that remain after applying the Ramsey and edge bounds.

| Order | Independence cap | Distinct graph6 records | Connected | Minimum-degree branches |
| ---: | ---: | ---: | ---: | :--- |
| 10 | 4 | 560 | 498 | Direct |
| 11 | 4 | 403 | 372 | Direct |
| 12 | 4 | 89 | 80 | Direct |
| 14 | 5 | 22,858 | 22,339 | 1, 2, 3 |
| 15 | 5 | 3,266 | 3,171 | 2, 3 |
| 16 | 5 | 2 | 2 | 3 |
| 18 | 6 | 247,732 | 244,362 | 1, 2, 3 |
| 19 | 6 | 147 | 145 | 2, 3 |
| 22 | 7 | 15,459 | 15,310 | 2, 3 |
| 23 | 7 | 0 | 0 | 3 (published control) |
| 26 | 8 | 0 | 0 | 3 |

The order-26 production run processed 15,459 cores and reached 940,503 attachment unions, with zero full assignments surviving the necessary conditions. The reference implementation processed the same inputs by a different order of generation and also reached zero assignments. The base catalog sizes and degree cases are logged in `logs/glue-control.log`, `logs/glue-26.log`, `logs/glue-26-resume.log` and `logs/glue-23-control.log`. The independent order-26 result is in `logs/reference-26.log`.

The checked order-25 graph consisting of $P$ and three disjoint triangles has independence number eight. Together with the empty upper class, this gives $\mathrm{PR}(C_4,K_9)=26$. Taking induced subgraphs gives $\alpha\ge9$ at orders 27 and 28, which is the rounded conjectured bound at those orders. Orders through 25 follow from the published earlier planar Ramsey values.

## Completed direct orders

Every connected isomorphism class in the target class was scored at orders 1–15. The unmodified streaming pipeline finished orders 1–14. The order-15 stream was interrupted after 13 minutes of planarity CPU. The in-process nauty continuation matched the entire order-14 independence histogram and finished all three order-15 residues. See `logs/standard-run.log`, `logs/fast-direct-comparison.log:1` and `logs/fast-direct-run.log:1`.

| Order | C4-free planar connected graphs | Minimum α | Violations |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 0 |
| 2 | 1 | 1 | 0 |
| 3 | 2 | 1 | 0 |
| 4 | 3 | 2 | 0 |
| 5 | 8 | 2 | 0 |
| 6 | 19 | 2 | 0 |
| 7 | 57 | 3 | 0 |
| 8 | 186 | 3 | 0 |
| 9 | 739 | 3 | 0 |
| 10 | 3,366 | 4 | 0 |
| 11 | 18,076 | 4 | 0 |
| 12 | 112,239 | 4 | 0 |
| 13 | 789,781 | 5 | 0 |
| 14 | 6,124,761 | 5 | 0 |
| 15 | 51,076,642 | 5 | 0 |

The direct searches scored a total of 58,125,881 connected isomorphism classes in the target class. The order-15 histogram includes 3,171 graphs with independence number five, agreeing with the independently generated connected order-15 Glue catalog. The in-process generator prunes only nonplanar induced prefixes. Planarity is hereditary, so such a prefix cannot extend to a target graph. The hooks remove graph6 streaming between generation and scoring. The order-16 direct attempt reached the cutoff with zero completed residues. This leaves the direct range at order 15. See `logs/fast-direct-run.log:2`.

## Consequences at larger orders

At order 30, a vertex of degree at most three leaves at least 26 vertices outside its closed neighborhood, so the order-26 result gives an independent 10-set. Otherwise the edge bound forces a 4-regular 60-edge graph. Such a graph is connected because every component of minimum degree four has at least 30 vertices by the same edge bound. It has 32 faces. A facial walk of length below five is a triangle since a repeated vertex in a walk of length two or four would force an immediate reversal at a degree-one vertex. If there are $t$ triangular faces, then $120\ge 5\cdot32-2t$ gives $t\ge20$. No edge belongs to two triangles, so $3t\le60$, with equality. Each vertex thus lies on two triangles, its four neighbors split into two adjacent pairs, and the graph is claw-free. Zhou's claw-free theorem gives $\alpha\ge\lceil300/31\rceil=10$. Taking induced subgraphs gives the conjecture at orders 31 and 32 as well. [Zhou, Theorem 1.2](https://arxiv.org/html/2611.19256v1#S1.Thmtheorem2) · [Zhou–Chen, Theorem 2](https://combinatorialpress.com/article/ars/Volume%20131/volume-131-paper-4.pdf)

Zhou–Chen's Corollary 1 gives minimum degree at most three at orders 34 and 38. The same closed-neighborhood argument gives $\alpha\ge11$ at order 34 using order 30, and $\alpha\ge12$ at order 38 using order 34. By monotonicity order 35 also has $\alpha\ge11$. These are additional established orders even if order 29 remains unresolved. The checked order-28, 32 and 35 graphs give the corresponding lower bounds. Consequently the planar Ramsey intervals for $K_{10},K_{11},K_{12}$ are $[29,30]$, $[33,34]$, and $[36,38]$. See `logs/ramsey-lower.log:3–5`. [Zhou–Chen, Corollary 1](https://combinatorialpress.com/article/ars/Volume%20131/volume-131-paper-4.pdf)

## Structured reproduction

Run `sh build.sh` first. The clique and split generator needs Python with NetworkX. The witness checker uses the standard library.

```sh
nice -n 10 python3 variants.py
for n in 4 7 8 11 12; do nice -n 10 scratch/skeleton -c "$n"; done
python3 - <<'PY' > scratch/figure.edgelist
import json
from pathlib import Path
p = json.loads(Path("certificates/kelly-figure1.json").read_text())
print(len(p["rotation"]), len(p["edges"]))
for edge in p["edges"]:
    print(*edge)
PY
nice -n 10 scratch/embedded_faces < scratch/figure.edgelist
n=26
nice -n 10 python3 variants.py --seed "$n" --output "scratch/local-${n}.edges"
nice -n 10 scratch/mutate "$((261119256 + n))" 20000 < "scratch/local-${n}.edges" > "scratch/local-${n}.out"
python3 harvest.py --local-log "scratch/local-${n}.out" "scratch/local-${n}.json"
python3 certificates/check.py "scratch/local-${n}.json"
```

## The completed order-29 subcase

A 29-vertex counterexample must have minimum degree three. A vertex of degree at most two leaves at least 26 vertices outside its closed neighborhood, which would yield an independent 10-set. The planar edge bound gives a vertex of degree at most three.

Let $v$ be a degree-three vertex and let $H=G-N[v]$. The core has order 25 and independence number at most eight. Every vertex of $H$ loses at most one neighbor, because two neighbors in $N(v)$ would form a 4-cycle through $v$. Thus $H$ has minimum degree at least two. It has minimum degree two exactly when some degree-three vertex of $G$ outside $N[v]$ shares a neighbor with $v$. The focused search exhausts this case by generating all such minimum-degree-two cores from the 22-vertex cap-seven catalog.

The focused run processed all 1,559,446 such cores. It deferred final planarity and output 15,836 candidate rows after worker-local exact deduplication. An exact second scan confirmed the independence cap nine and absence of 4-cycles in all rows. Both nauty's original planarg and NetworkX's Left-Right planarity test accepted zero. See `logs/branch29.log:1–4`, `logs/order29-degree2-core-planarg.log` and `logs/branch29-lr-planarity.log:1`.

It follows that any possible counterexample at order 29 has no pair of nonadjacent degree-three vertices with a common neighbor. The subgraph induced by its degree-three vertices would have components that are isolated vertices, edges or triangles. An induced two-edge path in that subgraph would give a forbidden pair. This restriction leaves the minimum-degree-three order-25 core case unresolved.

The full run finished the order-21, minimum-degree-two, cap-seven layer with 24,707,527 distinct records. Expansion of that source into order 25 was projected at about 151 minutes on three workers from a 1,000-core sizing pilot. The main job switched to the complete subcase above. See `logs/glue-29-resume.log`, `logs/glue-25-d3-profile.log` and `STATUS.md`.

The independent order-25 replay processed all 15,459 earlier cores and regenerated the same sorted 1,559,446 distinct records byte for byte. Its SHA-256 is `fd371ea826f2cdb3a7e252f89205843abe9881251d650f36b670fd52cbd01c8d` (`logs/reference25-complete.log:3`). The 25-vertex input catalog and the 29-vertex candidate rows are retained as compressed graph6 files under `certificates/`.

```sh
gzip -dc certificates/cores-25-a8-degree2.g6.gz > scratch/order25-degree2.g6
nice -n 10 python3 run_branch.py math_c4planar_1129 scratch/order25-degree2.g6 --workers 3 --deadline "$job_deadline"
gzip -dc certificates/order29-degree2-candidates.g6.gz | nice -n 10 scratch/nauty2_9_3/planarg -u
nice -n 10 scratch/verify-glue 25 8 2 < certificates/cores-22-a7.g6 |
    LC_ALL=C nice -n 10 sort --parallel=1 -S 256M -T scratch/tmp -u > scratch/reference25.g6
cmp scratch/order25-degree2.g6 scratch/reference25.g6
```

## Sampled search of the remaining order-29 case

The fixed sample selected one million evenly spaced rows from the 24,707,527 sorted order-21 degree-two cores. It reconstructed order 25 at minimum degree three and independence cap eight. The 60,616 worker outputs deduplicated to 50,474 distinct planar graphs. Reconstructing order 29 at independence cap nine from all of those graphs gave zero candidates. This was sampled coverage of the remaining branch. See `logs/probe29.log:1–5`. The exact final sample is in `certificates/sampled-25-a8-degree3.g6.gz`, with its round-trip check in `logs/retained-catalogs.log:3`.

```sh
gzip -dc certificates/sampled-25-a8-degree3.g6.gz |
    nice -n 10 scratch/glue 29 9 3 --stop-on-hit
```
