RESULT: yes
Shipped: REFEREE.md, a cross-family referee verdict that PR(C4,K9) = 26 is established and new, based on an independent rebuild of every catalog layer.

**Overall verdict.** PR(C4,K9) = 26 is established as a computer-assisted result, and as far as I could search it has not been published before. It settles the t = 9 case of the 2008 Sun–Yang–Lin–Song formula and of Zhou's Conjecture 1.1, and it confirms the value that formula predicted.

**This is AI work.** The producer (GPT-6.2 Sol) and the referee (claude-opus-5-5) are both AI models. No human has checked the producer's claims or this report.

- **CONTROLS:** I reproduced S(14,5) = 22,858 two ways: by direct `geng -f 14 | planarg | afilter 5` with no reconstruction, and by my own reconstruction code. Both give SHA-256 6b4e3a72…, the producer's hash (`logs/direct14-compare.log`). Order 15 also agrees: 3,266 by both methods, SHA f0df9b57… (`logs/direct15-compare.log`). My S(22,7) of 15,459 graphs is byte-identical to the producer's `certificates/cores-22-a7.g6` (`logs/catalog-sha256.log`). I independently re-derived the published values PR(C4,K5) = 13, PR(C4,K7) = 20 and PR(C4,K8) = 23 as empty layers. No assumption overrode a control.
- **CONTRADICTING:** I disagree with the producer in four places, none of which changes the result.
  - (i) The producer's two implementations share nauty's planarity routine, canonical labelling and pruning, and report identical intermediate counts. That makes them partly independent, not fully (REFEREE.md, item 3).
  - (ii) The order-30 deduction relied on Zhou's unrefereed Theorem 1.2. I replaced it with a direct computation: the only planar cubic girth-≥5 root on 20 vertices is the dodecahedron, so the 4-regular case is the icosidodecahedron graph, with α = 10 (`logs/root20.log`).
  - (iii) The upper end of the "26–27" prior interval is the producer's own easy derivation and not a printed bound.
  - (iv) "New" should say that the value matches the 2008 conjectured formula.
- **LABELS:** Each verdict is tied to a file and line:
  - Item 1: `logs/witness-referee.log:2,4`.
  - Item 2: `../c4planar/SEARCH.md:11-20,40` against `logs/catalog-sha256.log`.
  - Item 3: `../c4planar/planar_fast.h:1-3`, `../c4planar/verify_glue.c:8-9`, `../c4planar/logs/reference-18.log:5`, `logs/S26-8-d3a.log`, `logs/S26-subset.log`.
  - Item 4: DS1 rev. 18 §9.1 and `papers/zhou.txt`.
  - Item 5: `../c4planar/SEARCH.md:88,90`, `papers/zc-03.png`, `logs/root20.log`.

## Verdicts (details in REFEREE.md)

| Item | Verdict |
|---|---|
| 1. Lower bound: 25-vertex witness, α = 8 | HOLDS. Own face tracing plus Euler, networkx LR test, no C4, α = 8 by two separate methods. The construction was already known (Zhou, Prop. 1.4). |
| 2. Order-26 reduction | HOLDS WITH CAVEATS. Depends on Dowden's edge bound, nauty planarity (cross-checked with networkx) and nauty canonical labelling. I found no missed case: disconnected graphs, empty arms, degree forcing and filter order were all checked. |
| 3. Implementations and controls | HOLDS WITH CAVEATS. The producer's two implementations are only partly independent. My third implementation matches every layer byte for byte, and all controls reproduce: plantri 233, planarg 5,974 and 71,885, and the K5, K7 and K8 empty layers. |
| 4. Prior art | HOLDS WITH CAVEATS. No earlier determination found. DS1 rev. 18 excludes planar Ramsey numbers, and Zhou (14 Nov 2026) treats only t ≤ 8 as known. Full texts of Sun 2008, Chen 2014 and Dudek–Ruciński were not accessible. |
| 5. Orders 27–28 and 30–38 | HOLDS. Orders 34 and 38 were re-derived from Dowden's bound with a parity argument, and order 30 by the dodecahedron computation. |

## What I ran

All of this ran in this directory on at most 3 cores. Total wall time was about 45 minutes, and peak RSS was under 0.4 GB.

- **Witness checks.** `src/check_witness.py` on the order-16, 22, 25, 28, 32 and 35 witnesses.
- **Catalog rebuild.**
  - Base layers S(10..13,4) by direct geng.
  - My reconstruction `src/rglue.c` (and its pruned variants `rglue_e.c` and `rglue_a.c`) built S(14..16,5), S(18..20,6), S(22..23,7) and S(26,8).
  - Every layer matches the producer's SHA-256.
  - At order 26 with my own S(22,7), 0 candidates.
- **Planarity cross-checks.**
  - An unpruned run on every 100th core produced 1,752,120 C4-free, α ≤ 8 candidates; planarg found 0 planar, and networkx found 0 planar in an 87,606-row sample.
  - All 79,684 order-23 candidates are nonplanar under both planarg and networkx.
- **Direct enumeration.** Orders 14 and 15 by direct geng; both match the reconstruction exactly.
- **Order-30 root check** (`src/root20.py`).
- **Prior-art search** by a sub-agent (arXiv, OpenAlex, Crossref, Semantic Scholar citations, DS1 PDF), plus my own reading of Zhou v1 and the Zhou–Chen scan.

## Reproduction

```sh
cd ~/dev/open-science/math_wave_1030/c4ref
tar xzf vendor/nauty2_9_3.tar.gz -C vendor && (cd vendor/nauty2_9_3 && ./configure && make geng planarg labelg)
mkdir -p bin && cc -O2 -o bin/afilter src/afilter.c && cc -O2 -o bin/rglue src/rglue.c && cc -O2 -o bin/rglue_e src/rglue_e.c
NA=vendor/nauty2_9_3; cc -O2 -I$NA -o bin/rglue_a src/rglue_a.c $NA/planarity.c $NA/nauty.o $NA/nautil.o $NA/naugraph.o \
   $NA/schreier.o $NA/naurng.o $NA/gtools.o $NA/naututil.o $NA/nausparse.o
for n in 10 11 12 13; do $NA/geng -fq $n | $NA/planarg -q | bin/afilter 4 | $NA/labelg -q | LC_ALL=C sort -u > cat/S$n-4.g6; done
./layer.sh S14-5-d1 1 5 cat/S12-4.g6; ./layer.sh S14-5-d2 2 5 cat/S11-4.g6; ./layer.sh S14-5-d3 3 5 cat/S10-4.g6
./layer.sh S15-5-d2 2 5 cat/S12-4.g6; ./layer.sh S15-5-d3 3 5 cat/S11-4.g6; ./layer.sh S16-5-d3 3 5 cat/S12-4.g6
#   merge each order with: LC_ALL=C sort -u cat/S14-5-d*.g6 > cat/S14-5.g6   (same for 15, 16, 18, 19, 22)
./layer.sh S18-6-d1 1 6 cat/S16-5.g6; ./layer.sh S18-6-d2 2 6 cat/S15-5.g6; ./layer_a.sh S18-6-d3 3 6 cat/S14-5.g6
./layer.sh S19-6-d2 2 6 cat/S16-5.g6; ./layer.sh S19-6-d3 3 6 cat/S15-5.g6; ./layer.sh S20-6-d3 3 6 cat/S16-5.g6
./layer.sh S23-7-d3 3 7 cat/S19-6.g6
./layer_a.sh S22-7-d2 2 7 cat/S19-6.g6; ./layer_a.sh S22-7-d3 3 7 cat/S18-6.g6     # ~6 CPU-min
./layer_a.sh S26-8-d3a 3 8 cat/S22-7.g6                                            # expect 0
cmp cat/S22-7.g6 <(LC_ALL=C sort -u ../c4planar/certificates/cores-22-a7.g6)
~/dev/open-science/.venv/bin/python -I src/check_witness.py witness/*.json
$NA/geng -cq -d3 -D3 -tf 20 | $NA/planarg -q | ~/dev/open-science/.venv/bin/python -I src/root20.py
```

The catalogs in `cat/` are kept (16 MB). The extracted nauty and plantri builds and `tmp/` were moved to the Trash after the run. The nauty 2.9.3 tarball is kept in `vendor/` (SHA-256 9fc4edae…).

## Is it new?

The referee job found nothing new; reproductions are not new. The producer's result is new, as far as I could search: it is the first determination of PR(C4,K9), settling the t = 9 case of a stated open problem (Zhou Conjecture 1.1 / Proposition 1.4). The value equals the 2008 conjectured formula.

The derived upper bounds PR(C4,K10) ≤ 30, PR(C4,K11) ≤ 34 and PR(C4,K12) ≤ 38 have not been compared with the Dudek–Ruciński table, which I could not access.

## Limitations

- All three implementations use nauty's `planarity.c` and canonical labelling. networkx cross-checks cover every order-23 rejection but only a sample at order 26.
- Dowden's edge bound is used as a published theorem.
- The fully unpruned order-26 run was too slow to finish on all cores. Its partial output was lost to a shell error, so no conclusion was drawn from it.
- Literature coverage excludes Google Scholar and full texts of three older papers.

## Next steps

- Before any public claim:
  - a human checks the reduction in REFEREE.md item 2 and the parity arguments in item 5;
  - someone reads Dudek–Ruciński and Chen et al. 2014 in full;
  - an outside run uses a non-nauty planarity tester (e.g. Boyer's edge-addition planarity suite) on the order-26 apex prune.
- Order 29 (PR(C4,K10) = 29?) is the next open case; the producer left the minimum-degree-3 core branch unfinished.
