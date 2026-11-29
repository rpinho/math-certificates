RESULT: yes
Shipped: an independent clean-room confirmation that PR(C4,K9) = 26. P(26,8) is empty by my own exhaustive gluing search, and the order-25 witness checks out from the definitions (planar, C4-free, α = 8). Every control passed. This is AI work (Claude Opus 5.5); no human has checked it.

Note on line order: the job rules want `Shipped:` as line 1, but this job's spec wants `RESULT:` as line 1. I followed the spec and put `Shipped:` on line 2.

Did I find something new? **No.** This is an independent re-derivation of a result someone else claimed (the GPT-6.2 Sol / Codex search). It is a check, not a new finding. Rule 2 (trivial/simple/method baselines) does not apply: there is no predictive score here.

## Claim checked

PR(C4,K9) = 26 means two things:
- (upper) every simple planar graph on 26 vertices contains a 4-cycle as a subgraph or an independent set of size 9;
- (lower) some planar C4-free graph on 25 vertices has α = 8.

I never read, listed or ran the producer's or the earlier referee's code. I used only `inputs/` (witnesses, the vendor tarballs of nauty 2.9.3 and plantri 5.8, and the Zhou–Chen page images) and code I wrote in `src/`.

## 1. Lower bound: witness check (`src/checker.py`, stdlib Python, no nauty)

For each witness the checker:
- rebuilds the graph and checks that it is simple;
- checks that each rotation is a permutation of that vertex's neighbourhood;
- traces faces and tests Euler's formula per component (V − E + F = 2C, with an isolated vertex counting one face);
- runs an independent planarity test: my own Demoucron–Malgrange–Pertuiset (DMP) path-embedding algorithm on each biconnected block;
- looks for a C4 by brute force over all 4-tuples;
- computes α exactly two ways (degree-branching recursion; Bron–Kerbosch maximum clique of the complement);
- checks that the claimed independent set is independent and has size α.

Command: `python3 -I src/checker.py witness inputs/witness/*.json` (output in `logs/witness_check.json`; exit 1 because the corrupted control is rejected, as it should be).

| witness | n | e | Euler on rotation | DMP planar | C4 | α (branch / BK) | claimed set | verdict |
|---|---|---|---|---|---|---|---|---|
| kelly-figure1 (control) | 16 | 26 | V−E+F=2, planar | yes | none | 5 / 5 | 5, independent | valid: PR(C4,K6) ≥ 17 |
| corrupted-figure1 (control) | 16 | 26 | planar | yes | none | 5 / 5 | **4** | **rejected**: claimed set size 4 ≠ α 5 |
| ramsey-lower-25 | 25 | 35 | V−E+F=2C (C=4) | yes | none | 8 / 8 | 8, independent | **valid: PR(C4,K9) ≥ 26** |
| ramsey-lower-28 | 28 | 38 | V−E+F=2C (C=5) | yes | none | 9 / 9 | 9, independent | valid: PR(C4,K10) ≥ 29 |

The corrupted copy has the same edges and rotation as Kelly's figure. Only its independent set differs: it claims a 4-set, which would mean α = 4 on 16 vertices, but α is 5. Both order-25 and order-28 witnesses are Kelly's graph plus disjoint triangles (3 and 4 of them).

## 2. Upper bound: reduction and lemmas

Notation. P(n,k) is the set, up to isomorphism, of planar, C4-free graphs on n vertices with α ≤ k. PR(C4,K_{k+1}) is the least n with P(n,k) = ∅. The upper half of the claim is P(26,8) = ∅.

**L1 (heredity).** Deleting a vertex keeps a graph planar and C4-free and does not raise α. So P(m,k) = ∅ implies P(m',k) = ∅ for all m' ≥ m. This also makes geng's PRUNE hook exact for the class, because geng builds each graph from an induced subgraph on one fewer vertex.

**L2 (Dowden's bound, cited).** A planar C4-free graph on n ≥ 4 vertices has at most 15(n−2)/7 edges. Source: Dowden, J. Graph Theory 2016, the bound the job allowed me to rely on. Zhou and Chen (Ars Combin. 131, 2017, p. 31–32 of the supplied pages) state the exact maximum ⌊15(n−2)/7⌋ − μ for n ≥ 30.

I use L2 in two places:
- (a) as a pruning rule e ≤ ⌊15(n−2)/7⌋;
- (b) to bound the minimum degree: δ ≤ ⌊2⌊15(n−2)/7⌋/n⌋ ≤ 3 for 4 ≤ n ≤ 29 (at n = 26: ⌊102/26⌋ = 3).

**The upper bound depends on L2.** I did not prove it. The sanity check in §3 only confirms it at n ≤ 12.

**L3 (C4-free local structure).** In a C4-free graph, two distinct vertices have at most one common neighbour (two would close a 4-cycle). So N(v) induces a matching: if a ∈ N(v) had two neighbours b, c in N(v), then b and c would share the two neighbours v and a.

**L4 (α split).** Let H = G − N[v] and N(v) = {a_1..a_d}. Then α(G) = max(1 + α(H), max over nonempty independent T ⊆ N(v) of |T| + α(H − N(T))). In particular α(H) ≤ α(G) − 1. Proof: an independent set either contains v, or meets N(v) in an independent T and meets H only outside N(T).

**L5 (gluing is complete).** Let G ∈ P(n,k), d = δ(G) (so d ≤ 3 by L2), and v a vertex of degree d. Then H = G − N[v] ∈ P(n−1−d, k−1). G is fixed by H, the sets S_i = N(a_i) ∩ V(H), and the matching M = G[N(v)]. `src/glue.c` enumerates every such (S_1..S_d, M), pruning only by these necessary conditions:
1. no two vertices of S_i have a common neighbour in H;
2. S_i ∩ S_j = ∅ for i ≠ j (a_i and a_j already share v);
3. if a_i a_j ∈ M, there is no H-edge between S_i and S_j;
4. degree constraints: deg(a_i) = 1 + |S_i| + [matched] ≥ d, and every x ∈ H has deg_H(x) + [x ∈ ∪S_i] ≥ d. So H is skipped if it has a vertex of degree < d−1, and every H-vertex of degree d−1 must be covered;
5. e(H) + d + Σ|S_i| + |M| ≤ ⌊15(n−2)/7⌋ (L2);
6. for every independent T ⊆ N(v) with |T| ≥ 2: α(H − ∪_{i∈T} S_i) ≤ k − |T| (L4). Witness independent sets are cached, which only speeds up rejections already proven;
7. symmetry: with no matching edge, the a_i are taken in strictly increasing order of S_i. With one matching edge (at most one for d ≤ 3), it is relabelled to a_0a_1 with S_0 ≤ S_1 and a_2 free.

Every leaf is rebuilt and re-verified from scratch: no pair of vertices with ≥ 2 common neighbours, exact α ≤ k on all of G, deg(v) = d, δ ≥ d, and the edge bound. A failure aborts with `BUG`; this never happened.

Planarity (nauty's planarity.c) is tested only at the leaf, and last. So every graph rejected only for nonplanarity is materialised and can be re-tested independently.

Each input H is also re-checked on entry: C4-free, and α ≤ k−1 by my own α code. So every catalog graph was independently re-validated when it was used.

The union over d = 0..3 of the outputs is exactly P(n,k). Disconnected graphs are covered: H may be disconnected (catalogs are built without `-c`), and d = 0 is the case G = H + K1.

**L6 (no Ramsey value is cited).** Gluing P(n,k) reads P(n−1−d, k−1) for d = 0..3, all built by this pipeline. A catalog is empty only because my run found P(R,k−1) = ∅ for some R ≤ m (then L1). So PR(C4,K2..K8) = 4, 7, 10, 13, 17, 20, 23 are recomputed here, not cited (table below). All seven published values from Chen et al., DAM 2014 (doi:10.1016/j.dam.2014.02.011) are reproduced: P(R−1,t−1) ≠ ∅ and P(R,t−1) = ∅ for each. None looked wrong.

**The final step.** P(26,8): d ≤ 3 by L2, and d = 0, 1, 2 would need H in P(25,7), P(24,7) or P(23,7), all empty because P(23,7) = ∅ (computed) plus L1. So d = 3 and H ∈ P(22,7) (15,459 graphs).

Gluing produced 16,268,390 labelled leaf graphs that pass every test except planarity. nauty's planarity code rejects all of them as nonplanar, and so does my DMP code (§4). Hence **P(26,8) = ∅**.

How the catalogs were built:
- α ≤ 1..5: directly by `geng -f` (C4-free) with my PRUNE hook (`src/prune_geng.c`: α ≤ k via my own α code, nauty planarity, Dowden), and independently by gluing. The two agree byte for byte.
- α ≤ 6, 7, 8: by gluing only. At α ≤ 6, order 16, I also checked gluing against direct generation.

## 3. Controls (all passed)

| control | expected | got | where |
|---|---|---|---|
| `plantri -u 10` (triangulations) | 233 | 233 | build/plantri58, rerun 08:15 |
| `geng -c 8 \| planarg` connected planar graphs | 5974 | 5974 | nauty planarity |
| same, my DMP (`checker.py dmpcount`) | 5974 | 5974 (5143 nonplanar) | non-nauty |
| DMP vs planarg graph by graph, all 274,668 graphs on 9 vertices | identical | identical (79,853 planar) | `cmp tmp/dmp9.g6 tmp/pl9.g6` |
| order-23 class, α ≤ 7 (PR(C4,K8) = 23) | empty | **0** | cat/P_23_7.g6 |
| order-22 class, α ≤ 7 | nonempty | **15,459** | cat/P_22_7.g6 |
| PR values t = 2..7 from my pipeline | 4, 7, 10, 13, 17, 20 | 4, 7, 10, 13, 17, 20 (first empty catalog) | table below |
| gluing vs direct geng, every (n,k) with k = 2..5, n ≤ 17 | identical files | identical (`cmp`, 47 catalogs; 31 of them glued at n ≥ 5, the rest n ≤ 4 base copies) | logs/glue_ctrl.txt |
| gluing vs direct geng, P(16,6) | identical | identical, 4,959,531 graphs, sha 620f2828… | logs/controls_c.out |
| witness controls | kelly valid, corrupted rejected | yes | §1 |
| Dowden sanity (max e of planar C4-free, n = 4..12, by geng -f \| planarg with no Dowden pruning) | ≤ ⌊15(n−2)/7⌋ | 4,6,7,9,11,13,16,18,20 vs 4,6,8,10,12,15,17,19,21 | logs/controls_c.out |
| regression after editing glue's reject output | P(14,5) unchanged | identical to direct | STATUS.md |
| order-26 rerun with all rejects saved | same leaf counts | 5,433,367 / 5,459,790 / 5,375,233 both runs | logs/np26_all.out |

## 4. Planarity independence (nauty vs my DMP)

Every graph the search rejects only for nonplanarity is listed below with the DMP verdict. DMP was written from the 1964 algorithm and shares no code with nauty.

| set | how many tested | DMP nonplanar | DMP planar (disagreements) | file |
|---|---|---|---|---|
| order 26, **all** rejects (16,268,390) | 16,268,390 | 16,268,390 | 0 | logs/dmp_np26_all_*.json |
| order 26, uniform random sample (exact multivariate-hypergeometric merge of per-worker reservoirs) | 150,000 | 150,000 | 0 | logs/dmp_np26_sample.json, logs/np26_sample.json |
| order 23, all rejects (P(23,7) step) | 7,195 | 7,195 | 0 | logs/dmp_np23.json |
| order 19 (α ≤ 6), uniform sample of 1,153,978 | 100,000 | 100,000 | 0 | logs/dmp_np19_sample.json |
| order 18 (α ≤ 6), uniform sample of 38,028,742 | 100,000 | 100,000 | 0 | logs/dmp_np18_sample.json |
| accepted P(22,7), all | 15,459 | 0 | 15,459 planar (agree) | logs/dmp_P22_7.json |
| accepted P(19,6), all | 147 | 0 | 147 planar (agree) | logs/dmp_P19_6.json |
| accepted P(18,6), sample | 100,000 | 0 | 100,000 planar (agree) | logs/dmp_P18_6_sample.json |

Not re-tested by DMP: the order-22 step's ~761 million nonplanar rejects (too many; not kept) and most of the order-18 rejects. A false "nonplanar" there would drop graphs from P(22,7) or P(18,6). The accepted-side checks and the gluing-vs-direct agreement at α ≤ 6, n = 16 are the evidence against that.

## 5. Catalogs: counts and SHA-256

Each catalog is the file `cat/P_<n>_<k>.g6`: nauty `labelg -q` canonical graph6, one per line, sorted with `LC_ALL=C sort -u`. The SHA-256 is of that exact file. The full list (174 files, including the direct `D_*` catalogs) is in `CATALOGS.tsv`. Catalogs not shown are empty by L1 (0-byte files, sha e3b0c442…b855): P(n,1) for n ≥ 5, P(n,2) for n ≥ 8, P(n,3) for n ≥ 11, P(n,4) for n ≥ 14, P(n,5) for n ≥ 18, P(n,6) for n = 21..25, P(24,7) and P(25,7). For k ≥ 6 only the orders the reduction needs were built (P(16,6) only as a control). Glued "nonplanar-rejects" counts are labelled (with repeats).

| α cap k | n | count | how built | direct == glue | SHA-256 (sorted canonical graph6) |
|---|---|---|---|---|---|
| 1 | 1 | 1 | direct (geng) |  | `ecf5de1a2ecc66a1876a832804c64f6b5125784e94c82285d9720621c613ab46` |
| 1 | 2 | 1 | direct (geng) |  | `fae4bfc454bd04363dcd5222772f2973b1193e1ff6f676e822a427323a677ef9` |
| 1 | 3 | 1 | direct (geng) |  | `8e71b38f493557683524eb45ca8f814efe19aa3c9d7e946c42a25658f532618e` |
| 1 | 4 | 0 | direct (geng) |  | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 2 | 1 | 1 | direct (geng) |  | `ecf5de1a2ecc66a1876a832804c64f6b5125784e94c82285d9720621c613ab46` |
| 2 | 2 | 2 | direct (geng) |  | `b7cd2a004ade86133158ffa94292f1d79a1fa154874706bf33b9e841cd3fa4cb` |
| 2 | 3 | 3 | direct (geng) |  | `bf447243879bc565247a65b612ce4c75708d9994d6cdd34faf3ba58df0f72004` |
| 2 | 4 | 4 | direct (geng) |  | `dbe0fd2ef03950c8b443fa3d7b40dc55620373a6518867ec8a0c777dcdb20d3f` |
| 2 | 5 | 4 | glue | yes | `f330e1973eb45ebac468f1471ca8ff6aa4cd7d7fae64d06592eac446e57ccd99` |
| 2 | 6 | 2 | glue | yes | `d61857caca396bbee18222736ff716d0ca43e483582a85408778b716f08e2082` |
| 2 | 7 | 0 | glue | yes | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 3 | 1 | 1 | direct (geng) |  | `ecf5de1a2ecc66a1876a832804c64f6b5125784e94c82285d9720621c613ab46` |
| 3 | 2 | 2 | direct (geng) |  | `b7cd2a004ade86133158ffa94292f1d79a1fa154874706bf33b9e841cd3fa4cb` |
| 3 | 3 | 4 | direct (geng) |  | `1d237c0da1c599bbd8f4cffdf1fd13171099276e9ca335a1e0c819e4be9b2bea` |
| 3 | 4 | 7 | direct (geng) |  | `d8a6a22c13419d3f9ac48d33c92dcb6bd6fa8bc50270b5e5ffec5b8e97118266` |
| 3 | 5 | 13 | glue | yes | `fcb17d3c172150155ed70ca8f60118f498e6b7b5a6cc14de6efbce4fbd62639d` |
| 3 | 6 | 22 | glue | yes | `1a9219e5a12ab388999d7c3bfde8d9aff97825f19256ba1eaac97a66e336683d` |
| 3 | 7 | 30 | glue | yes | `bf3c428411bb82a207bb65f0e7e0c9d2dbe704079db57fe81ee621ca2ca44572` |
| 3 | 8 | 22 | glue | yes | `65b07ebd4f29c6d4029d6c8d7c73758d9d45cff1b4d08a2ae1c465e3a8d594c7` |
| 3 | 9 | 8 | glue | yes | `90e90478f194a458fac8b882d5f73d1e9c46778c3b822111c64fcb969bb56b59` |
| 3 | 10 | 0 | glue | yes | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 4 | 1 | 1 | direct (geng) |  | `ecf5de1a2ecc66a1876a832804c64f6b5125784e94c82285d9720621c613ab46` |
| 4 | 2 | 2 | direct (geng) |  | `b7cd2a004ade86133158ffa94292f1d79a1fa154874706bf33b9e841cd3fa4cb` |
| 4 | 3 | 4 | direct (geng) |  | `1d237c0da1c599bbd8f4cffdf1fd13171099276e9ca335a1e0c819e4be9b2bea` |
| 4 | 4 | 8 | direct (geng) |  | `79ed1970fd6f427e903bda398f3454b135bb39e26653f8458b9b670346fe05be` |
| 4 | 5 | 17 | glue | yes | `6530004e835f776cf325b5474a2997ea67d220f19e84f8a78a3b9f3d6e129498` |
| 4 | 6 | 38 | glue | yes | `556f39de3416b1e073d988b0f68a25762b005bccc7f0ef0039660a5fd0975854` |
| 4 | 7 | 85 | glue | yes | `558f71230100ffa41f56b855859fb7f092ee2b63077723589537b68d5a7e80f6` |
| 4 | 8 | 190 | glue | yes | `c835273868383b564ba28e762ac6d78c3731e850174afb8b1d0247613671797c` |
| 4 | 9 | 384 | glue | yes | `4f8c623ba5b3b0850ae77423f13a8aec78301f8f0e64a5b877e0c58328bf83fe` |
| 4 | 10 | 560 | glue | yes | `2ee17a9646514e02faf16c16e360dd0eeb7a6d30deaba252754feb1341324411` |
| 4 | 11 | 403 | glue | yes | `e08f53df08db8142a4271a7b66379ab19c200ad814a77dc5d49005a05458174f` |
| 4 | 12 | 89 | glue | yes | `2c4eec8809275a030331e96c4f03b991463e5a003887bccc621d5dd4eed165cc` |
| 4 | 13 | 0 | glue | yes | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 5 | 1 | 1 | direct (geng) |  | `ecf5de1a2ecc66a1876a832804c64f6b5125784e94c82285d9720621c613ab46` |
| 5 | 2 | 2 | direct (geng) |  | `b7cd2a004ade86133158ffa94292f1d79a1fa154874706bf33b9e841cd3fa4cb` |
| 5 | 3 | 4 | direct (geng) |  | `1d237c0da1c599bbd8f4cffdf1fd13171099276e9ca335a1e0c819e4be9b2bea` |
| 5 | 4 | 8 | direct (geng) |  | `79ed1970fd6f427e903bda398f3454b135bb39e26653f8458b9b670346fe05be` |
| 5 | 5 | 18 | glue | yes | `1f5a8ac3facbb74bc450a1a07ada1ce058d73569b9a09a3f69369dbf5d8f9a22` |
| 5 | 6 | 43 | glue | yes | `a68de91b0d0008c439bbc8be01099d18aefe4e83644ee422e34d3c11d48cc877` |
| 5 | 7 | 110 | glue | yes | `9f90ea45ea9a390a88e25375eeb68a43ecd290a4cbd96c9a1473afdd25bccc3c` |
| 5 | 8 | 307 | glue | yes | `5be4d2ac88b1a7de41bb6d151bacbf27dd08ba5a042c5e8a0736177613bf1cef` |
| 5 | 9 | 955 | glue | yes | `4458ea7901386b7a0ce8d5cb85002289e1f810dab9a891a71c2bd1d00a021b1e` |
| 5 | 10 | 3147 | glue | yes | `8c72afd61c71a17c9cee3e1788b49543430c79d9414b86643cd91c1c22cad41f` |
| 5 | 11 | 10137 | glue | yes | `022a8c05ed6dc0a733898b14acbd02d32a2a3e277235ef737bf49d5194737fd2` |
| 5 | 12 | 25843 | glue | yes | `fb70c21b1a62d044bd1c5037991dc4ce18e7b0e5d1f6762ccf73af251cd7b546` |
| 5 | 13 | 38319 | glue | yes | `42057c1424e6c84fc48c75f78fc16ea7fde07299557418d2e3f30e843458408c` |
| 5 | 14 | 22858 | glue | yes | `6b4e3a72bd38cb77865eeb7a2ce2d896030b9fa016ab67ca2146b14576e2009c` |
| 5 | 15 | 3266 | glue | yes | `f0df9b57498a4d2c13dfd024930336f32a47c915bc7839e272fc771ab0c66b4b` |
| 5 | 16 | 2 | glue | yes | `49b0403fa9b4043bde6a54e9bec141d084a9e220f4a18658388ccc7656596323` |
| 5 | 17 | 0 | glue | yes | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 6 | 16 | 4959531 | glue | yes | `620f2828c24953de3c45bed673dd453c3d8d52cd76c9dc5a75a49afc46008ea0` |
| 6 | 18 | 247732 | glue |  | `91348d893ba5220924372a44dbef9aecd09c89a7542bb3ce41d0febf36a468c2` |
| 6 | 19 | 147 | glue |  | `238a77d4fa186bb256eefe6505b8300d2a62321320a0d49c6921674910cf777e` |
| 6 | 20 | 0 | glue |  | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 7 | 22 | 15459 | glue |  | `2ba35d78d947c551617d913d334e44865a9ce96f463e6161073195c3dd981679` |
| 7 | 23 | 0 | glue |  | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 8 | 26 | 0 | glue |  | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

## 6. Referee rubric

- `CONTROLS:` No assumption overrode a control; every control in §3 passed. Checked: `cmp` of the 31 glued (n ≥ 5) vs direct catalogs for k = 2..5 (logs/glue_ctrl.txt), `cmp cat/P_16_6.g6 cat/D_16_6.g6` (4,959,531 lines), plantri 233, planarg/DMP 5974, P(23,7) = 0 lines, P(22,7) = 15,459 lines. The one assumption not tested by a control, Dowden's bound, is listed as such. It was checked only for n ≤ 12 (logs/controls_c.out).
- `CONTRADICTING:` No contradicting data was dropped. The order-26 run produced 0 planar outputs (logs/glue_26_8_3_{0,1,2}.log: `planar_out=0`). DMP disagreed with nauty on 0 of the graphs tested (§4 table and logs/dmp_*.json). The corrupted witness was rejected, and that rejection is reported, not hidden (logs/witness_check.json).
- `LABELS:` No label was trusted without checking it against the raw data. The witnesses' `independent_set` fields were re-derived: α computed two ways from the edge lists, which caught the corrupted file's size-4 label. "Kelly figure 1, α = 5" was recomputed (5/5). The published PR values were recomputed from my catalogs. Each catalog graph was re-checked on input to glue (C4-free, α ≤ k−1). nauty's planarity verdicts were re-checked by DMP (§4).

## 7. Limits of this check

- **Dowden's bound is cited, not proven.** Both pruning (rule 5) and the restriction to d ≤ 3 depend on it. If it failed at some n ≤ 26, graphs with more edges or with minimum degree 4 could be missed.
- **nauty is trusted for isomorph rejection.** geng's isomorph rejection and labelg's canonical form are both used in the direct and the glued pipelines, so a canonical-labelling bug that merged non-isomorphic graphs would affect both identically. The glue-vs-direct agreement does not rule that out.
- The order-22 nonplanar rejects (~761M) were not DMP-re-tested. Only the accepted side of P(22,7) was (all 15,459 planar under DMP).
- The DMP implementation is my own. It is validated against planarg on all 274,668 graphs with 9 vertices and on 5,974/11,117 connected 8-vertex graphs, but not on large orders except by agreement with nauty.
- I did not prove the C code correct. The protection is that every leaf is fully re-verified, and that two different generation methods agree wherever both are feasible (k ≤ 5 all orders; k = 6, n = 16).
- The Zhou–Chen page images were read only for the statement of their theorem. I did not check its proof.

## 8. Reproduction

Work dir `~/dev/open-science/math_wave_1030/c4clean`. Build: untar both vendor tarballs into `build/`, then `./configure && make geng labelg planarg shortg countg` in nauty and `make plantri` in plantri. Then:

```
gcc -O3 -march=native -DMAXN=WORDSIZE -DWORDSIZE=32 -DPRUNE=c4prune -I$N -Isrc -o bin/gengc4 $N/geng.c src/prune_geng.c $N/planarity.c $N/gtoolsW.o $N/nautyW1.o $N/nautilW1.o $N/naugraphW1.o $N/schreierW.o $N/naurng.o
gcc -O3 -march=native -I$N -Isrc -o bin/glue src/glue.c $N/planarity.c $N/gtools.o $N/nauty.o $N/nautil.o $N/naugraph.o $N/schreier.o $N/naurng.o
src/pipeline.sh direct N K                     # P(N,K) by geng -f + prune
src/pipeline.sh glue N K                       # P(N,K) by gluing (k=2..5: n=5..R; k=6: 18,19,20; k=7: 22; then src/finish.sh: 23, 26)
python3 -I src/checker.py witness inputs/witness/*.json
src/controls_after.sh; src/controls_c.sh; src/np26_all.sh
```

Wall times: P(18,6) 95 s, P(22,7) 3046 s, P(23,7) < 1 s, P(26,8) 144 s (rerun 139 s), DMP on all order-26 rejects 940 (whole script incl. 139 s rerun: 1079) s. All on 3 workers at nice 10. Full list in `logs/runs.tsv` and `REPLAY.json`.

## 9. Next steps

- A Kuratowski-subgraph certificate for each order-26 reject would make the nonplanarity claim checkable without trusting either planarity code.
- A proof of, or a formal reference check for, Dowden's bound at n ≤ 26.

VERDICT: HOLDS
