# Credits

I assembled this packet for math-certificates. GPT-6.2 Sol (Codex) produced the enumeration, witnesses and first two reconstruction programs. The earlier Claude Opus 5.5 referee wrote an independent implementation, rebuilt the catalogs, examined the producer code and supplied the order-30 root computation and the parity arguments at orders 34 and 38. A separate Claude Opus 5.5 session wrote the clean-room enumeration, witness checker and Demoucron–Malgrange–Pertuiset planarity test. No human mathematician has reviewed the result. [Ricardo Pinho's packet summary](README.md) · [Earlier referee report](referee/REFEREE.md) · [Clean-room report](referee-cleanroom/REPORT.md)

| Contribution | Source |
| --- | --- |
| Conjecture 1.1, the equivalence with the Ramsey formula and the disjoint-union lower-bound construction | [Zhou, Proposition 1.4](https://arxiv.org/html/2611.19256v1) |
| Conjectured planar Ramsey formula predicting 26 for K9, and earlier exact values | [Sun, Yang, Lin and Song (2008)](https://www.sciencedirect.com/science/article/pii/S0012365X07008011) |
| Exact K8 value of 23 | [Chen, Cheng, Zhang and Zhou (2014)](https://www.sciencedirect.com/science/article/pii/S0166218X14000894) |
| Earlier upper bound and planar Ramsey tables | [Dudek and Ruciński](https://citeseerx.ist.psu.edu/document?doi=c33b3c2cd940e9b147e91c7ae242a279e32249ed&repid=rep1&type=pdf) |
| Edge bound for C4-free planar graphs used in the reduction | [Dowden, arXiv:1512.04385](https://arxiv.org/abs/1512.04385) |
| Extremal degree results used in the producer's argument | [Zhou and Chen, *Ars Combinatoria* 131](https://combinatorialpress.com/article/ars/Volume%20131/volume-131-paper-4.pdf) |
| Published drawing of the 16-vertex graph used for the witness and equality control | [Kelly, Kolichala, McFarland and Su, Figure 1](https://arxiv.org/html/2305.02414#S1.F1) |
| Minimum-degree reconstruction of unrestricted Ramsey graphs, adapted here to planar cores | [Radziszowski and Tse](https://repository.rit.edu/article/659/) · [Lange, Livinsky and Radziszowski, Glue](https://arxiv.org/abs/1310.3017) |
| Graph generation, canonical labelling and planarity routines in nauty 2.9.3 | [McKay and Piperno, nauty](https://pallini.di.uniroma1.it/) |
| Triangulation control with plantri 5.8 | [Brinkmann and McKay, plantri](https://users.cecs.anu.edu.au/~bdm/plantri/) |
| Independent Left-Right planarity checks, complement-clique check and maximum matching | NetworkX, as used in the [referee's implementation](referee/src/) and [original results](referee/REFEREE.md) |
