# Clean-room referee: candidate C47 <= 1149/320 = 3.590625 (upper bound)

Referee: Claude Opus 5.5 (Anthropic), cross-family to the producer (gemini-4-neon-medium). This is an AI review. No human has reviewed it.
Date: 2026-12-01. Certificate: `../c47u_r1/certs/C47-upper-new.json`, SHA-256 `a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e` (I recomputed it with `shasum -a 256`).
I did not read, import or run any producer code (`search/`, `verify/`). I read only the producer's REPORT.md and the certificate.

## Summary

| Check | My checker (`check_c47u.py`, Fraction + arb at 128 bits) | Kirschenman `verify_arb.py` (unmodified) | Kirschenman `verify_mpmath.py` (unmodified) |
|---|---|---|---|
| parameters | 1<alpha<2, c>0, 1/h an integer: ok | - | - |
| C1 K0 >= 0 | **pass**: 1184 cells, 2338 exact Bernstein boxes | pass | pass |
| C2 K0 >= 1 on D | **pass**: 272 cells, 481 exact Bernstein boxes | pass (also the 2^-28-extended version) | pass |
| C3 half mass < bound | **pass**: [3.590624918022182182258752852321472757 +/- 2.54e-37] | [3.590624918022182182258752852 +/- 7.64e-28] | [3.5906249180221821822587528523...] |
| C4 A K0 >= 0 | **partial**: see (b); a subset of cells only | pass, 33,248 boxes, depth 9, 42.9 s, 167 MB | pass, 41,877 boxes, depth 20, 169 s, 253 MB |

The certified half mass is 1149/320 minus 8.1978e-8. That gap is small but rigorous: it is an exact rational plus one arb ball of radius 2.5e-37.

## (a) Definition and theorem

**Definition** (Tao's table, `constants/47a.md`, fetched live 2026-12-01 06:30 UTC with `gh api`, blob `dd1a215bf476b4bfc0a5e4a5c0aacd96554abd6e`, saved in `ext/tao/47a.md`), verbatim:

> Let $c_d$ be the smallest constant such that for every $f\in L^1(\mathbb{R}^d)$ and every $\alpha>0$,
> $$\alpha\,\bigl\lvert\{x\in\mathbb{R}^d:\ M_d f(x)\ge \alpha\}\bigr\rvert\ \le\ c_d\,\lVert f\rVert_1.$$
> We define $C_{47}\ :=\ c_2,$ the optimal weak-type $(1,1)$ constant of the centered Hardy–Littlewood maximal operator associated to axis-parallel squares in $\mathbb{R}^2$.

Upper-bound rows, verbatim (comments shortened with "..."):

> | $9$ | [Tao2006] | ... |
> | $4$ | [Tao2010] | ... |
> | $3.879$ | [Lin2026] | Comparison with an explicit kernel for the Cauchy generator ... which gives $c\_2\le 3.879$. Formalized in Lean 4 ... |
> | $3.59123^*$ | [Tom2026] | Tejasvi Singh Tomar, refining Yongxi Lin's kernel comparison principle. Theorem 1.2; ... Preprint, not peer reviewed. |
> | $3.590869$* | [Kir2026] | Exact `1000000/1000099` rescaling of `[Tom2026]`'s spline-plus-radial comparison kernel ($\alpha = 47/40$, $R = 33/20$, $h = 1/32$), proving $C\_{47} = c\_2 < 3590869/1000000 = 3.590869$ ... |

**Theorem used** (Tomar v5, `paper/main.tex` at `3af09fc`, Theorem 2.1 "[Lin]", line 135-137), verbatim:

> Let $0<\alpha<2$ and let $K\in L^1(\R^2)$ be even, with $K\ge0$ almost everywhere, $K\ge1$ almost everywhere on $D$, and $AK\ge0$ on $\R^2\setminus\{0\}$. Then $c_2\le\frac12\int K$.

Here $D=\{|u|+|v|\le1\}$ (the square in coordinates $T(u,v)=(u+v,u-v)$, with the Jacobian cancelling, Tomar section 2.1). $A$ is the sum of the two 1-D $\alpha$-stable second-difference operators (Tomar eq. (2.1)). "$AK\ge0$" is in the distributional sense (line 133). Tomar's Lemma 3.1 (regularity) shows that for this kernel family, with finitely many $a_{ij}$ and $1<\alpha<2$, the pointwise values of $AK$ at points with $uv\ne0$ and $r\ne R$ give the distribution. So pointwise $AK_0\ge0$ off the axes and off $r=R$ is enough. Kirschenman's $C^2$ axis taper and the $2^{-28}$-extended obstacle are therefore not needed under Tomar's a.e. statement. They do no harm.

**Hypotheses and the certificate fields each one constrains.** The kernel is $K_0=c\Psi(r)+S$, with $\Psi=(r^{-\alpha}-R^{-\alpha})_+$ and $S=\sum a_{ij}B(u/h-i)B(v/h-j)$, symmetrised over signs and the swap $i\leftrightarrow j$.
- Range of $\alpha$, evenness and $L^1$: `alpha` (Tomar section 3 needs $1<\alpha<2$), `R`, `h`, and the symmetric expansion of `a`. Evenness and swap symmetry follow from the construction. $L^1$ holds because the support is compact and $r^{-\alpha}$ is integrable in 2-D when $\alpha<2$.
- C1, $K_0\ge0$: `c`, `R`, `alpha`, `h`, `a`.
- C2, $K_0\ge1$ on $D$: the same fields.
- C3, $\frac12\int K_0=c\alpha R^{2-\alpha}/(2-\alpha)+\frac{h^2}{2}\sum a_{ij}<$ `bound`: `c`, `alpha`, `R`, `h`, `a`, `bound`. I re-derived this formula from $\int B=1$ and the diamond area $2r^2$.
- C4, $AK_0\ge0$ for $uv\ne0$, $r\ne R$: all fields. It uses Tomar's Lemmas 3.2-3.5 (B-spline generator with $\kappa=-2/(\alpha(1-\alpha)(2-\alpha)(3-\alpha))$, $C_\alpha$, the interior $I(d)$ form, and the exterior $J$ form) together with Kirschenman's equivalent hypergeometric forms.

**Changed parameters.** `alpha=47/40`, `R=33/20` and `h=1/32` are identical to Tomar's and Kirschenman's. Only `c` (179929097/10^8) and the 1,076 rational `a_ij` changed. The maximum index is 65, inside the 67-knot box my checker covers. The theorem places no constraint on `c` or `a` beyond C1-C4. So the candidate stays inside what the proof allows.

## (b) My own interval checker

`check_c47u.py` was written from the theorem and the formulas above. It uses only `fractions.Fraction` and python-flint `arb` at 128 bits: no float literals, no `float()`, no `math.*`. Each condition is checked on $0\le v\le u$, which the symmetries justify. Coordinates are in knot units $s=u/h$, $t=v/h$.
- **C3**: the spline sum is an exact rational, $-14485949689/51200000000$. The radial term is an arb ball. Half mass = **[3.590624918022182182258752852321472757 +/- 2.54e-37]**, against the claimed `[3.590624918022182182258752852 +/- 7.64e-28]`: the two agree to all 28 published digits. `bound - half >= 8.1977817817741e-8`.
- **C1/C2**: on each knot cell (and sub-box), $S$ is an exact bicubic. $c\Psi$ is replaced by a rational quadratic minorant in $r$: the Taylor expansion with $\min\Psi''$ on the box, taken at the far radial end near the origin. That is valid because $\Psi''$ decreases on $(0,R)$, and $\Psi$ is convex beyond $R$. Nonnegativity of $K_0$ (C1), or of $K_0-1$ (C2), is then proved by exact rational Bernstein coefficients with de Casteljau subdivision. The cells cut by $r=1$ ($s+t=32$ is a knot anti-diagonal because $h=1/32$) use a Duffy map onto the triangle. A negative Bernstein corner where $\Psi\equiv0$ would be an exact counterexample. None occurred. Result: **C1 pass** (1184 nonzero cells), **C2 pass** (272 cells, $r\le1$).
- **C4**: the closed forms are $AS=\kappa h^{-\alpha}\sum_m|s-m|^{3-\alpha}P_m(t)+\ldots$ (Tomar eq. 3.2), the interior $A\Psi=C_\alpha r^{-2\alpha}+4I(R-r)+2I(R+u-v)+2I(R+v-u)$, with $I(d)=\frac{R^{-2\alpha}}{2\alpha}{}_2F_1(\alpha,2\alpha;2\alpha+1;1-d/R)$ (my own Euler-integral derivation), and the exterior $A\Psi=2J(u,v)+2J(v,u)$. For $J$, $J_x$ and $J_y$ I derived my own ${}_2F_1$ antiderivatives $G_\mp$. Before trusting these forms I compared them with direct mpmath quadrature of the defining second-difference integral at 4 points: interior, exterior with $r=1.676$, near the origin with $r=0.055$, and on the diagonal (`spot_quad.py`). They agree to within the omitted $[0,10^{-10}]$ piece: 4.2103967 vs 4.2103970, 0.0893036 vs 0.0893045, 8941.6593 vs 8941.6580, 12.7352145 vs 12.7352145.
  The bound on each box is the best of three: a mean-value form with an interval gradient, where the radial gradient is enclosed by the monotonicity of $C_\alpha r^{-2\alpha-1}$, $I'(d)$, $-J_x$ and $-J_y$ (I proved that each of these is monotone: Tomar Lemma 3.5 and the moving-support argument); a corner form (minimum corner value minus the gradient width times the box width over 4); and monotone radial bounds near the origin, the axis and the cut-off. Boxes are split into quarters, up to depth 22. Cells where $K_0\equiv0$ are skipped, because there $AK_0\ge0$ follows from C1.
  **Scope actually run:** my C4 sweep fully certified these knot cells (in order of completion, from `run_main_v1_C1C2C3.log`): (0,0): 396 boxes, depth 5, min lower bound 367.89860200; (1,1): 1288 boxes, depth 6, min lower bound 0.7303481638; (2,2): 2405 boxes, depth 6, min lower bound 21.390357002; (2,1): 13245 boxes, depth 8, min lower bound 0.0609000580; (1,0): 18653 boxes, depth 10, min lower bound 0.0001996151; (3,3): 2941 boxes, depth 7, min lower bound 6.9577830572; (3,2): 17325 boxes, depth 8, min lower bound 0.0126176645;  Every certified lower bound is positive, and no box failed. A later run on cells (49,4), (60,0), (45,10) and (30,5), which include the exterior near-minimum region, finished no cell within its 560 s limit (`c4_subset_orig.log`). **So my own C4 is NOT a full-domain check.** For C4 over the full domain I rely on Kirschenman's two unmodified verifiers (part (c)).

## (c) Kirschenman's verifiers and perturbations

Kirschenman's verifiers come from `git clone https://github.com/willk30/optimization-certificates` at `c1ead4cfdde623a57d3a60f8b8abe56337095927`. I ran them unmodified (logs in `kir_runs/`):
- `verify_arb.py` on the certificate: **ACCEPT**, C3 `[3.590624918022182182258752852 +/- 7.64e-28]`, C4 33,248 boxes, depth 9. Took 42.9 s, peak RSS 167 MB.
- `verify_mpmath.py`: **ACCEPT**, C4 41,877 boxes, depth 20. Took 169 s, peak RSS 253 MB.

Perturbations I made (`perturb/`). In the table, "my checker" means `check_c47u.py`:

| perturbation | Kirschenman arb | my checker |
|---|---|---|
| P1 raise `a[20,10]` by 1/1000 | REJECT C3 (mass 3.5906288) | REJECT C3 (mass [3.590628824272182182...]) |
| P2 lower the claimed bound to 3.590624 (< half mass) | REJECT C3 | REJECT C3 |
| P3 change parameter `c` to `c*9999/10000` | REJECT (obstacle, unresolved box in cell (23,23)) | REJECT C1 (cell (23,23)) and C2 (32 cells along r=1, e.g. (15,15), (30,0)) |
| P4 change parameter `R` to 167/100 | REJECT C3 (mass 3.6293) | REJECT C3 (mass 3.62932) |
| P5 raise `a[1,0]` by 1/2 with bound 4 (only C4 can catch it) | REJECT C4 (cell (1,0)) | REJECT C4: unresolved box at depth 22 in cell (1,0). The value at its centre is +1.08e-4, so this is a failure to certify, not a proved negative value |
| P6 set `a[60,0] = -1/1000` (outer region) | REJECT C1 (cell (58,0)) | REJECT C1, exact: S equals -795733/1800000000 at a knot corner in cell (60,0) |

## (d) Prior art (read-only, 2026-12-01 ~07:05 UTC)

- `gh pr list -R teorth/optimizationproblems --state open --search 47a` returned none. A broader open search (C47, maximal, Kirschenman, 3.59) found only #499, which is about C68 and does not touch 47a.
- The latest merged PR touching 47a is #468 (2026-11-29, a consolidation). The live page's best proposed upper bound is still Kirschenman's 3.590869* and the certified record is Lin's 3.879. Nothing listed is at or below 3.590625.
- Kirschenman's repository head is now `5ce59e3` (2026-11-29). `gh api .../compare/c1ead4c...5ce59e3` shows no changed files under `c47*`.
- Is it new? **Yes.** If the bound holds, 1149/320 = 3.590625 is below the best published upper bound, 3.590869*, under the same definition. The margin is 2.44e-4.

## Referee questions

- `CONTROLS:` No assumption overrode the controls. Both unmodified Kirschenman verifiers ACCEPT the certificate (logs `kir_runs/arb_C47-upper-new.log`, `kir_runs/mpmath_C47-upper-new.log`). His verifier REJECTs all 6 perturbations (`kir_runs/arb_P*.log`), and so does mine (see the table in (c)). My C3 matches his to 28 digits.
- `CONTRADICTING:` Nothing that contradicts the conclusion was dropped. I found no failing box or negative value: C1 and C2 had 0 failures in `run_main_v1_C1C2C3.log`, and C4 had none in the cells I ran. One limit stands: I did not run my own C4 on every cell (see (b)).
- `LABELS:` I trusted no label without checking it. I recomputed the certificate SHA-256. I re-derived the mass formula, the $I(d)$ and $J$ closed forms, and the generator normalisation, and checked them against quadrature (`spot_quad.py`). I read the theorem's hypotheses from Tomar's source rather than from the producer's REPORT.

## Limitations

- My own C4 sweep was too slow to cover all 1184 cells in the time available: the first-order bounds need about 10^4 boxes per cell near the origin. Full C4 coverage rests on Kirschenman's two unmodified verifiers, which are independent of the producer but written by one author. My checker confirms C1, C2 and C3 completely, and C4 on the cells listed.
- The comparison principle is Lin's, proved in Tomar's preprint (not peer reviewed). Neither Lean proof covers this kernel.
- The certified slack below 1149/320 is 8.2e-8. It is rigorous but small.

## Reproduce

```
PY=python3
$PY -I check_c47u.py ../c47u_r1/certs/C47-upper-new.json --only C1,C2,C3 --workers 6
$PY -I c4_subset.py ../c47u_r1/certs/C47-upper-new.json 49,4 48,4 ...   # C4 on listed cells
$PY -I spot_quad.py ../c47u_r1/certs/C47-upper-new.json                 # formula vs quadrature
cd ext/kir/c47-upper && $PY verify/verify_arb.py <cert> && $PY verify/verify_mpmath.py <cert>
sh run_perturb.sh
```

## Verdict

Under Lin's comparison principle (Tomar's Theorem 2.1), the certificate establishes C47 <= 1149/320 = 3.590625, provided C1-C4 hold. My independent checker proves C1, C2 and C3 over the full domain. C3 matches the claimed half mass to 28 digits, with a rigorous slack of 8.2e-8. Kirschenman's two unmodified verifiers ACCEPT all of C1-C4. Both his checker and mine reject every perturbation. The caveats:
(1) My own C4 covered only the cells listed in (b), so a full independent C4 is still open.
(2) The comparison principle comes from a preprint, and the result has had no human review.
(3) The slack is only 8.2e-8.

VERDICT: HOLDS WITH CAVEATS
