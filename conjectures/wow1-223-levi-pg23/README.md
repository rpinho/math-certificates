# Written on the Wall conjecture 223 is false

This is a computer-checked counterexample. I used AI on both sides. The counterexample was found by an AI agent run (GPT-6.2 Astra). A separate Claude Opus 5.5 session refereed it in a clean room, without the producer's code. No human mathematician has checked it.

**VERDICT: COUNTEREXAMPLE.** Lean status: none. [Clean-room report](referee-cleanroom/REPORT.md) · [Statement-fidelity check](EQUIVALENCE.json)

## The conjecture

Siemion Fajtlowicz's program Graffiti generated the conjectures collected in *Written on the Wall*. Item 223 appears on printed page 74 of the July 2004 compilation, dated August 3, 1988. It sits under the heading of conjectures for graphs of girth at least five. It says that the second smallest eigenvalue of the Laplacian is at most n / independence. The exact wording is in SOURCE.md.

Page 52 of the list defines the Laplacian as the matrix with each vertex degree on the diagonal, −1 for adjacent vertices and 0 otherwise. Here n is the number of vertices and independence is the independence number α. The second smallest Laplacian eigenvalue is also called the algebraic connectivity. [Written on the Wall, July 2004 compilation](https://github.com/RoucairolMilo/refutation-COCOON2022/blob/795ff6797ee3875cd36d715515099a48568a451a/wow-july2004.pdf) · [Verbatim statement and definitions](SOURCE.md) · [Statement refuted here](STATEMENT.md)

## The counterexample

The projective plane PG(2,3) over the field with three elements has 13 points and 13 lines. Each line holds four points and each point lies on four lines. Its Levi graph joins every point to the lines through it, giving a 4-regular bipartite graph on 26 vertices with 52 edges. Two points share exactly one line, so the graph has no cycle of length four. Being bipartite, it has no odd cycle either. Its girth is six, so it meets the hypothesis of the conjecture.

The 13 points are pairwise non-adjacent, and the graph has a perfect matching, so the independence number is 13 and n / independence is 2. The Laplacian characteristic polynomial is x(x − 8)(x² − 8x + 13)¹². The spectrum is therefore 0 once, 4 − √3 twelve times, 4 + √3 twelve times and 8 once. The second smallest eigenvalue is 4 − √3, about 2.268, whether eigenvalues are counted with multiplicity or not. It exceeds 2 because (4 − 2)² = 4 is larger than 3. The inequality of conjecture 223 fails. [Certificate](certificate/levi-pg23.edges) · [Witnesses](certificate/levi-pg23.witness.json) · [Checker output](referee-cleanroom/logs/checker.out)

## A wider family, not certified here

The same argument works for the Levi graph of every projective plane of order q at least three. Such a graph is (q + 1)-regular and bipartite with girth six. Its adjacency eigenvalues are ±(q + 1) and ±√q, so its algebraic connectivity is q + 1 − √q. Its independence number is half the vertex count, so n / independence is 2. Since q + 1 − √q exceeds 2 exactly when q is three or more, all these planes violate conjecture 223. The Fano plane, of order two, gives the Heawood graph, which satisfies it. The Hoffman–Singleton graph also violates it. It has 50 vertices, girth five and independence number 15, and its Laplacian spectrum is 0, 5 and 10, so its algebraic connectivity 5 exceeds 50/15. These cases follow from the standard spectra. This packet certifies only PG(2,3).

## How it was checked

The clean-room referee received only the verbatim statement, the instance claim and the Written on the Wall PDF with its page images. It read the conjecture and the definitions of the Laplacian and of eigenvalues on the page images. It then wrote its own certificate generator and checker. [Clean-room report, §1](referee-cleanroom/REPORT.md)

The checker reads the published edge list, so the file in this packet is the one that gets checked. Every decision uses integers and fractions. It checks the vertex and edge counts, regularity and simplicity. It finds the girth by breadth-first search from every vertex, and separately from bipartiteness, the absence of two vertices with two common neighbours and an explicit 6-cycle. It rebuilds PG(2,3) from the one-dimensional subspaces of the three-dimensional vector space over the field with three elements, requires the certificate to match it edge for edge, and verifies the projective-plane axioms. It checks the independent set pair by pair and the perfect matching edge by edge. It computes the Laplacian characteristic polynomial by the Faddeev–LeVerrier recursion over the integers. It confirms that polynomial against fraction-free Bareiss determinants at 27 points and compares it coefficient by coefficient with x(x − 8)(x² − 8x + 13)¹². As a second route to the final comparison, Descartes' rule of signs on the shifted polynomial shows that exactly one Laplacian eigenvalue is at most 2. The rule is exact here because the Laplacian is symmetric. [Checker](referee-cleanroom/checker.py) · [Certificate generator](referee-cleanroom/make_certificate.py)

The same checker also runs controls, and prints its verdict only if they pass. The 5-cycle, the Petersen graph and the Heawood graph all have girth at least five and satisfy the bound. Their independence numbers come from exhaustive search, and their spectra from the same exact polynomial route. A separate script runs the checker on six corrupted certificates and expects it to refuse each one. The corruptions are a deleted edge, a rewired edge, a degree-preserving switch that creates a 4-cycle, a duplicated edge, a false independent set and a false matching. The checker refused all six. A floating-point eigenvalue computation outside the packet agreed with the exact spectrum. [Negative controls](referee-cleanroom/negative_controls.py) · [Their output](referee-cleanroom/logs/negative_controls.out) · [Clean-room report, §3](referee-cleanroom/REPORT.md)

A separate statement-fidelity check compared the instance claim with the verbatim source. The producer is GPT-6.2 Astra, and the gate chose its referee from another model family, claude-opus-5-5. That is the same model as the clean-room referee, run as a separate call that saw only the two statements. It returned PASS for the instance scope. [Fidelity record](EQUIVALENCE.json) · [Clean-room attestation](REPLAY.json)

There is no statistical holdout for an exact check of one explicit graph.

## Replay

From this folder, with Python 3.8 or later and the standard library only:

```sh
python3 -IB referee-cleanroom/checker.py            # ends with VERDICT: COUNTEREXAMPLE, exit 0
python3 -IB referee-cleanroom/negative_controls.py  # ends with NEGATIVE CONTROLS: PASS, exit 0
```

The generator rewrites the two certificate files, byte for byte, from the definition of PG(2,3). Run it in a scratch copy of this folder to compare them.

## Limits

- No human mathematician has reviewed this result, and there is no Lean formalization.
- Priority is limited to the sources searched on 2026-11-29. Item 223 carries no later annotation in the July 2004 compilation and appears nowhere else in it. It is absent from the Graffiti conjectures that Roucairol and Cazenave tabulate and refute. I found no mention of it in the other refutation papers and surveys I could reach, or in a GitHub code search. I could not read the full text of the Aouchiche–Hansen survey, the only source likely to give a status, or a 2026 LION chapter on the largest Laplacian eigenvalue. A general web or Scholar search was not run. [Roucairol and Cazenave, Table 1](https://arxiv.org/abs/2409.18626)
- The verdict rests on reading "2-nd smallest eigenvalue of Laplacian" as the second entry of the increasing Laplacian spectrum, and "independence" as the independence number. Counting eigenvalues with or without multiplicity gives the same answer.
- Only the PG(2,3) instance is certified. The wider family above is stated without a certificate.

## References

- S. Fajtlowicz, *Written on the Wall*, July 2004 compilation, conjecture 223 on page 74, Laplacian on page 52, conventions on page 1. [PDF](https://github.com/RoucairolMilo/refutation-COCOON2022/blob/795ff6797ee3875cd36d715515099a48568a451a/wow-july2004.pdf)
- M. Aouchiche and P. Hansen, a survey of automated conjectures in spectral graph theory, *Linear Algebra and its Applications* (2010). [DOI](https://doi.org/10.1016/j.laa.2009.06.015)
- M. Roucairol and T. Cazenave, refutation of spectral graph theory conjectures with search algorithms. [arXiv:2409.18626](https://arxiv.org/abs/2409.18626) · [Monte Carlo search, arXiv:2207.03343](https://arxiv.org/abs/2207.03343)
- A related refutation of another conjecture in the same girth section of the list, using Moore graphs. [WOW-284 on arXiv](https://arxiv.org/abs/2607.27452)

[Credits](CREDITS.md)
