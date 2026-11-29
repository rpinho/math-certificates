# PR(C4,K9) = 26

This is a computer-assisted result. I used AI on both sides. GPT-6.2 Sol in Codex produced the search. Two separate Claude Opus 5.5 sessions refereed the result. No human mathematician has checked it.

**VERDICT: HOLDS.** Lean status: none. [Clean-room verdict](referee-cleanroom/REPORT.md) · [Earlier referee verdict](referee/REFEREE.md)

## The question

PR(C4,Kt) is the smallest number of vertices at which every simple planar graph contains a cycle of length four or an independent set of size *t*. The cycle can have chords. An independent set consists of vertices with no edges between them, and α(G) is the largest size of such a set in G.

> Every $n$-vertex $C_4$-free planar graph satisfies $\alpha(G)\geq\frac{5n}{16}$.

This is Zhou's Conjecture 1.1. Proposition 1.4 shows its equivalence to a formula for the planar Ramsey numbers. The result here confirms the value 26 predicted by Sun, Yang, Lin and Song in 2008. The general conjecture remains open. [Zhou, arXiv:2611.19256v1](https://arxiv.org/html/2611.19256v1) · [Verbatim conjecture and definitions](SOURCE.md) · [Statement proved here](STATEMENT.md)

The published exact values went through K8. Chen, Cheng, Zhang and Zhou proved PR(C4,K8) = 23 in *Discrete Applied Mathematics* in 2014. The printed K9 upper bound was 29, according to the producer's citation to Dudek and Ruciński. The referee could not verify that table in full. The earlier K8 result and Dowden's bound already implied an upper bound of 27. A graph at that order has a vertex of degree at most three. At least 23 vertices lie outside its closed neighborhood, so an independent eight there extends to nine. The referee found no earlier determination of the exact K9 value in the sources searched. [Prior-art record](code/PRIOR_ART.md) · [Referee, item 4](referee/REFEREE.md)

## Why the answer is 26

**Lower bound.** Take the 16-vertex graph P in Figure 1 of Kelly, Kolichala, McFarland and Su, and add three disjoint triangles. An independent set can take five vertices from P and one from each triangle. The resulting planar, C4-free graph has 25 vertices and α = 8. This is the known construction in Zhou's Proposition 1.4. The certificate gives the edges, the cyclic order of the neighbors and a maximum independent set. The checker traces faces to verify the planar embedding, tests all vertex pairs for a 4-cycle and searches for a larger independent set. [Figure 1](https://arxiv.org/html/2305.02414#S1.F1) · [Certificate](certificates/ramsey-lower-25.json) · [Checker](certificates/check.py)

**Upper bound.** Suppose a 26-vertex planar C4-free graph had α ≤ 8. Dowden's bound gives a vertex of degree at most three. Degree at most two would leave at least 23 vertices outside its closed neighborhood, where the K8 result supplies an independent eight. Adding the vertex would give nine. Thus a minimum-degree vertex has three neighbors. Removing it and its neighbors leaves a 22-vertex core with α ≤ 7. The catalog contains all 15,459 such cores, including disconnected ones. The Glue reconstruction puts back the vertex and three neighbors in every admissible way. Two neighbors can share no core vertex, and the edges among the three neighbors form a matching. The enumeration tests attachments against the degree, independence, cycle and planarity conditions. The order-26 class was empty. [Reduction and enumeration](code/SEARCH.md) · [Producer run](logs/glue-26-resume.log) · [Referee run](referee/logs/S26-8-d3a.log)

## Which orders follow

Zhou's bound now holds at every order through **28**. The published Ramsey values cover through 25. At orders 27 and 28, any induced subgraph on 26 vertices supplies the required nine independent vertices. The bound also holds at orders **30–32, 34–35 and 38**. Order 29 remains open. The producer completed one order-29 subcase and sampled the remaining branch. [Search record](code/SEARCH.md)

At order 30, a vertex of degree at most three leaves room for an independent nine outside its closed neighborhood. In the remaining case, Dowden's bound and a face count force a 4-regular line graph. The referee enumerated the connected cubic graphs of girth at least five on 20 vertices. The dodecahedron was the only planar root. Its maximum matching has size ten, so its line graph has α = 10. Induced subgraphs give the same lower bound at orders 31 and 32. [Root check](referee/src/root20.py) · [Result](referee/logs/root20.log)

At orders 34 and 38, the referee used Dowden's bound and parity. If every degree were at least four, counting triangular faces rules out 77 edges at order 38. The remaining degree-four cases leave an even-degree subgraph of edges outside triangular faces. At order 34 it would have two edges. At order 38 it would have one or four. The first two sizes are impossible for a nonempty simple even-degree graph, and four such edges form a forbidden 4-cycle. A vertex of degree at most three therefore exists at each order. Deleting its closed neighborhood and adding the vertex to an independent set gives α ≥ 11 at order 34 and α ≥ 12 at order 38. Order 35 follows from 34. [Referee, item 5](referee/REFEREE.md)

| Planar Ramsey number | Inclusive interval | Known lower-bound witness |
| --- | --- | --- |
| PR(C4,K10) | [29, 30] | [28 vertices, α = 9](certificates/ramsey-lower-28.json) |
| PR(C4,K11) | [33, 34] | [32 vertices, α = 10](certificates/ramsey-lower-32.json) |
| PR(C4,K12) | [36, 38] | [35 vertices, α = 11](certificates/ramsey-lower-35.json) |

The earlier referee did not compare these three upper bounds against the full Dudek–Ruciński table.

## How it was checked

**Clean-room referee.** The referee received the witnesses with the producer and earlier referee code withheld. The clean-room referee rebuilt the core catalogs and recovered all seven published values from K2 through K8. At order 26 its gluing search reached 16,268,390 labelled candidates, counting repeats. Nauty rejected every candidate as nonplanar. The referee ran its own Demoucron–Malgrange–Pertuiset planarity test on every rejection and found zero disagreements. Its witness checker also recovered α = 8 on the order-25 graph by two exact searches. [Catalog counts](referee-cleanroom/CATALOGS.tsv) · [Full order-26 comparison](referee-cleanroom/logs/np26_all.out) · [Witness output](referee-cleanroom/logs/witness_check.json) · [Clean-room attestation](REPLAY.json)

The referee used Dowden’s published edge bound to limit both the minimum degree and the number of edges. As a sanity check it measured the largest edge counts in an enumeration with the edge-bound pruning disabled at orders 4 through 12. Nauty’s isomorphism rejection and canonical labelling remain trusted. DMP accepted all 15,459 order-22 cores, but the order-22 nonplanar rejections received no DMP check. At order 18 it tested a sample of the rejections. The larger-order deductions come from the earlier referee. [Edge-count control](referee-cleanroom/logs/controls_c.out) · [Order-22 accepted cores](referee-cleanroom/logs/dmp_P22_7.json) · [Clean-room report, §§4 and 7](referee-cleanroom/REPORT.md) · [Dowden](https://arxiv.org/abs/1512.04385)

**Earlier referee (non-clean-room).** The producer's two implementations are partly independent. One chooses the union of the attachment sets first, the other chooses the sets one at a time. They use different independence checks and share nauty's planarity code, canonical labelling and pruning rules. Claude Opus 5.5 wrote a third reconstruction from scratch, rebuilt every layer, and obtained byte-identical catalogs and an empty final class. The referee also read the producer code to assess independence. [Producer reconstruction](code/glue.c) · [Second implementation](code/verify_glue.c) · [Referee reconstruction](referee/src/rglue.c) · [Pruned referee variant used at order 26](referee/src/rglue_a.c)

The referee recovered the 233 triangulations on ten vertices with plantri, and 5,974 and 71,885 connected planar graphs on eight and nine vertices with planarg. It reproduced the empty K5, K7 and K8 layers. Both producer implementations and the earlier referee used nauty for planarity. NetworkX agreed on every one of the 79,684 order-23 rejections. At order 26 the referee ran an unpruned search on every hundredth core, then checked every twentieth candidate from that subset with NetworkX. All 87,606 were nonplanar. The full unpruned run stopped early and its partial output was lost. The exhaustive order-26 conclusion uses the completed pruned run. [Triangulations](referee/logs/plantri-control-referee.log) · [Connected planar counts](referee/logs/planarg-control-referee.log) · [Catalog counts](referee/logs/catalog-sha256.log) · [Order 23](referee/logs/lr-S23.log) · [Order 26 sample](referee/logs/S26-subset.log)

I replayed the graph certificates when assembling this packet. Figure 1 gave equality, the order-25 and order-28 graphs had α = 8 and 9, and the corrupted Figure 1 failed because a larger independent set exists. The referee checker recomputed planarity, C4-freeness and α for all six referee witnesses. There is no statistical holdout for an exact witness check or an exhaustive finite enumeration. [Earlier packaging replay, with paths relative to the packet root](referee/REPLAY.json)

**What remains unchecked.** A human mathematician still needs to check the reduction and parity arguments. Full readings of Dudek–Ruciński and Chen et al. (2014) remain outstanding. The referee also lacked the full 2008 paper. [Referee limitations and next steps](referee/REPORT.md)

## Replay

From this folder, use Python 3.10 or later. The producer checker uses the standard library. The clean-room witness checker also uses the standard library. The earlier referee checker needs NetworkX.

```sh
python3 -IB certificates/check.py --expect equal certificates/kelly-figure1.json
python3 -IB certificates/check.py certificates/ramsey-lower-25.json
python3 -IB certificates/check.py certificates/ramsey-lower-28.json
python3 -IB certificates/check.py --expect equal certificates/corrupted-figure1.json  # expected exit 1
python3 -IB referee-cleanroom/src/checker.py witness certificates/ramsey-lower-25.json certificates/ramsey-lower-28.json
python3 -IB referee-cleanroom/src/checker.py witness certificates/kelly-figure1.json
python3 -IB referee-cleanroom/src/checker.py witness certificates/corrupted-figure1.json  # expected exit 1
python3 -IB referee/src/check_witness.py referee/witness/*.json
```

For the producer's full reconstruction, use a fresh working directory so the archived logs stay intact. The build uses clang, nauty 2.9.3, plantri 5.8 and a sort implementation supporting the options in the runner. The original build script obtains the two releases if they are absent. Run the following with Bash from the packet folder.

```bash
set -eu -o pipefail
packet=$PWD
work=$(mktemp -d)
cp -R "$packet/code/." "$work/"
cd "$work"
sh build.sh
deadline=$(python3 -c 'import time; print(int(time.time()) + 10800)')
python3 run_glue.py replay 26 8 --workers 3 --deadline "$deadline"
python3 run_glue.py replay 23 7 --workers 3 --deadline "$deadline"
python3 verify_catalog.py replay 14 15 16 18 19 22 23 26 --workers 3 --deadline "$deadline"
gzip -dc "$packet/certificates/cores-22-a7.g6.gz" | cmp - scratch/glue-catalog/n22-a7.g6
wc -l scratch/glue-catalog/n26-a8.g6  # expected 0
```

The compressed order-22 catalog and the larger order-25 catalog both fit in this packet. The order-22 SHA-256 is `2ba35d78d947c551617d913d334e44865a9ce96f463e6161073195c3dd981679` for the raw graph6 and `b7e57e027a2a348f4ed4922f8dbdc5193aa7eb7f188247bfd8febccb780a5e51` for the gzip file. The order-25 catalog belongs to the separate, incomplete order-29 investigation. [Order-22 catalog](certificates/cores-22-a7.g6.gz) · [Order-25 catalog](certificates/cores-25-a8-degree2.g6.gz)

The referee documents preserve their original working-directory names. In this packet, producer sources and notes are under **code**, producer evidence is under **logs** and **certificates**, and the earlier referee's files are under **referee**. For an earlier-referee rebuild, use a fresh copy of its sources and layer scripts, create the bin, cat, logs, tmp and vendor directories, and supply nauty 2.9.3. Use the build and layer commands in the original report, merging each order's degree branches before using it as input. Compare the resulting order-22 catalog with the decompressed copy above. [Original referee commands](referee/REPORT.md)

The sealed clean-room sources, reports and cited logs are under **referee-cleanroom**. The original shell scripts refer to the referee’s own work directory. To repeat that enumeration, adapt the work directory in a scratch copy before running the commands in §8. The witness commands above run directly from the packet. [Sealed files and hashes](referee-cleanroom/SHA256SUMS) · [Clean-room reproduction](referee-cleanroom/REPORT.md)

## References

- Zhou, Conjecture 1.1, Proposition 1.4 and the known lower-bound construction. [arXiv v1](https://arxiv.org/html/2611.19256v1)
- Sun, Yang, Lin and Song, the 2008 planar Ramsey formula. [Discrete Mathematics](https://www.sciencedirect.com/science/article/pii/S0012365X07008011)
- Chen, Cheng, Zhang and Zhou, the published K8 value, 2014. The DOI in the clean-room report’s lemma L6 is a transcription error. Zhou’s bibliography gives the DOI linked here. [Discrete Applied Mathematics](https://doi.org/10.1016/j.dam.2014.02.002) · [Zhou’s bibliography](https://arxiv.org/html/2611.19256v1#bib.bib3)
- Dudek and Ruciński, earlier planar Ramsey bounds. [Planar Ramsey tables](https://citeseerx.ist.psu.edu/document?doi=c33b3c2cd940e9b147e91c7ae242a279e32249ed&repid=rep1&type=pdf)
- Dowden, the extremal edge bound for C4-free planar graphs. [arXiv:1512.04385, cited in referee item 2](https://arxiv.org/abs/1512.04385)
- Zhou and Chen, extremal minimum degrees, *Ars Combinatoria* 131. [Paper](https://combinatorialpress.com/article/ars/Volume%20131/volume-131-paper-4.pdf)
- Kelly, Kolichala, McFarland and Su, the equality graph P. [Figure 1](https://arxiv.org/html/2305.02414#S1.F1)
- Radziszowski and Tse, and Lange, Livinsky and Radziszowski, reconstruction of cycle–clique Ramsey graphs and the Glue method. [Earlier work](https://repository.rit.edu/article/659/) · [Glue, §2.2](https://arxiv.org/abs/1310.3017)
- McKay and Piperno, nauty and canonical labelling. [nauty](https://pallini.di.uniroma1.it/)
- Brinkmann and McKay, plantri. [plantri](https://users.cecs.anu.edu.au/~bdm/plantri/)

[Credits](CREDITS.md)
