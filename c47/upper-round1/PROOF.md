# Proof Basis and Scope (C47 Upper Round 1)

## Analytic theorem (unchanged, unrefereed)

This round introduces **no new analytic lemma**. Every analytic step is taken verbatim from Yongxi Lin's comparison principle as proved in Tejasvi Singh Tomar's preprint (Theorem 2.2 and Lemmas 3.1, 3.2 and 3.4–3.6 in [Tomar's v5 paper source](https://github.com/tejasvi/square-maximal-weak-type/blob/3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a/paper/main.tex), commit `3af09fc359ce262f4a7f63d34b0d97e6d4d95d1a`, October 2026, not peer reviewed), paired with Will Kirschenman's `[Kir2026]` verification framework ([Kirschenman's proof document](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/PROOF.md), commit `c1ead4cfdde623a57d3a60f8b8abe56337095927`, November 2026):

1. **Comparison principle (Lin; Tomar Theorem 2.2):** Let $0 < \alpha < 2$ and let $K \in L^1(\mathbb{R}^2)$ be even, with $K \ge 0$ almost everywhere (C1), $K \ge 1$ almost everywhere on the unit diamond $D = \{|u| + |v| \le 1\}$ (C2), and $AK \ge 0$ on $\mathbb{R}^2 \setminus \{0\}$ in the distributional sense (C4), where $A = -|D_u|^\alpha - |D_v|^\alpha$ is the sum of the two 1-D $\alpha$-stable second-difference operators. Then $c_2 \le \frac{1}{2} \int_{\mathbb{R}^2} K(u,v)\,du\,dv$ (C3).
2. **Kernel family and regularity (Tomar Section 3, Lemma 3.1):** For $1 < \alpha < 2$, compactly supported even kernels of the form
   $$K_0(u,v) = c\,(r^{-\alpha} - R^{-\alpha})_+ + \sum_{i,j} a_{ij}\, B(u/h - i)\, B(v/h - j), \qquad r = |u| + |v|,$$
   symmetrised under sign changes and $u \leftrightarrow v$ with cubic B-spline $B$, satisfy the regularity hypotheses so that pointwise $A K_0 \ge 0$ off the axes $uv = 0$ and off $r = R$ implies distributional positivity.
3. **Closed forms and extended-obstacle / axis-taper verifier framework (`[Kir2026]`):** Kirschenman's [Arb verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_arb.py) and [mpmath verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_mpmath.py) check C1, the $2^{-28}$-extended obstacle C2 ($K_0 \ge 1 + 2^{-28}$ on $0 < r \le 1 + 2^{-28}$), C3 ($\frac{1}{2}\int K_0 < \text{bound}$), and C4 ($A K_0 \ge 0$ off the axes and $r = R$) over the full continuum domain via interval/ball arithmetic and Bernstein control nets, together with Kirschenman's $C^2$-tapered axis representative.

Neither Tomar's preprint nor Kirschenman's verifier framework is peer reviewed or mechanically formalized in Lean for this kernel. This round inherits that exact verification boundary; the asterisk remains.

## What this round changes

This round re-optimises **only** the radial coefficient `c` and the `1076` exact rational spline weights `a[i,j]` in [certificates/C47-upper-new.json](certificates/C47-upper-new.json) (SHA-256 `a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e`), keeping the grid and generator parameters identical to `[Tom2026]` and `[Kir2026]`:

- **Unchanged parameters:** `alpha = 47/40`, `R = 33/20`, `h = 1/32` (rigorous, `comparison.py`).
- **Changed parameters:** `c = 179929097/100000000` and `1076` rational spline weights `a[i,j]` with maximum knot index `65` (rigorous, `comparison.py`).
- **Claimed bound:** `1149/320 = 3.590625` (rigorous, `referee/check_c47u.py`), with certified half-mass `[3.590624918022182182258752852321472757 +/- 2.54e-37]` and rigorous slack `8.2e-8` (rigorous, `referee/check_c47u.py`).

## Quantitative checks

- **Full-domain C1, C2, C3, and C4:** accepted across the full domain by Will Kirschenman's unmodified [Arb verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_arb.py) (`python-flint` 96-bit Arb, `33248` C4 boxes) and unmodified [mpmath verifier](https://github.com/willk30/optimization-certificates/blob/c1ead4cfdde623a57d3a60f8b8abe56337095927/c47-upper/verify/verify_mpmath.py) (`mpmath.iv` + outward-rounded integer loop, `41877` C4 boxes), cloned from pinned commit `c1ead4cfdde623a57d3a60f8b8abe56337095927`.
- **Clean-room AI referee checks:** the clean-room AI referee's own float-free `Fraction` + 128-bit Arb checker ([referee/check_c47u.py](referee/check_c47u.py)) proved C1, C2, and C3 over the full domain and C4 on seven knot cells near the origin (`(0,0)`, `(1,1)`, `(2,2)`, `(2,1)`, `(1,0)`, `(3,3)`, `(3,2)`), and rejected all six perturbations; full-domain C4 rests on Kirschenman's two unmodified verifiers (see [referee/README.md](referee/README.md) and [referee/REFEREE.md](referee/REFEREE.md)).
