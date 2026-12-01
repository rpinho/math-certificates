# Credits (C68 Round 4)

This round builds directly on Will Kirschenman's work, and sits at the end of the `constants/68a.md` lower-bound chain:

1. **Will Kirschenman (`willk30`, `[Kir2026]`, PR #439 and consolidation PR #455):** proved the annulus Green's-function Möbius pseudodistance, hyperbolic Kirszbraun, Case-2 Minkowski–Jensen $p_0$-bonus, and unified moment-duality framework (`c68-korenblum-lower/PROOF.md` at commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`), reached `901/2000 = 0.4505*`, and wrote the unmodified C99/GMP/MPFR-320 verifier `verify_mpfr` that certifies this round's certificate out of the box.
2. **Chunjie Wang (`[Wang2011]`, `[Wang2025]`):** established the annular coefficient approach and published lower bounds `0.28185` (2011) and `0.3554` (2025).
3. **Frank Wikström (`[Wik2026]`, arXiv:2607.17748):** introduced the moment-duality criterion with rational atoms plus Lebesgue tail and certified `0.4263`, the strongest unasterisked lower bound on `constants/68a.md`.
4. **Ricardo Pinho (`rpinho`, `[Pin2026]` PR #239 and `[Pin2026b]` PR #299):** introduced the two-zero covering-strip Schwarz bound with hyperbolic Jung (`0.432*`, PR #239) and the contact-row moment correction (`0.447*`, PR #299).
5. **V. Patankar (`vidigoat`, `[Pat2026]`, PR #274):** introduced the flux (period) lemma and half-diameter enclosing lemma (`0.446*`, PR #274), independently replayed by **A. Canli** (`[Can2026]`).
