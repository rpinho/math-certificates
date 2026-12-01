# Credits (C47 Upper Round 1)

This round builds directly on Will Kirschenman's and Tejasvi Singh Tomar's work, on top of Yongxi Lin's comparison principle, following the upper-bound chain on `constants/47a.md`:

1. **Will Kirschenman (`willk30`, `[Kir2026]`, PR #423 and consolidation PR #468):** developed the dual continuum interval verifiers (`verify_arb.py` and `verify_mpmath.py`), the $C^2$-tapered axis representative, and the $2^{-28}$-extended obstacle check at commit `c1ead4cfdde623a57d3a60f8b8abe56337095927`, reached `3590869/1000000 = 3.590869*` via exact rescaling of Tomar's kernel, and supplied the unmodified verifiers that certify this round's certificate across the full domain.
2. **Tejasvi Singh Tomar (`[Tom2026]`, PR #321 via Ricardo Pinho and consolidation PR #468):** introduced the fractional-Laplacian spline-plus-radial comparison ansatz ($\alpha = 47/40$, $R = 33/20$, $h = 1/32$), proved Theorem 2.1 and Lemmas 3.1–3.5 in his v5 preprint (commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a`), and reached `3.59123*`.
3. **Yongxi Lin (`[Lin2026]`):** introduced the kernel comparison principle for the planar centered maximal operator over squares and proved the Lean-4-formalized bound `3.879` (Palomar `PALOMAR-2026-09-19-000002`), the strongest unasterisked upper bound on `constants/47a.md`.
4. **Terence Tao (`[Tao2006]`, `[Tao2010]`):** classical Vitali covering upper bounds `9` and `4`.
