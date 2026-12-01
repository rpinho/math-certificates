# Referee report: candidate C68 >= 4519/10000 (Korenblum's constant)

Referee: clean-room, cross-family (Claude), 2026-11-30. Job dir `math_wave_1030/c68_referee5/`.
Certificate: `cert/record_0.4519.json` (copied from `../c68_r4/certificates/`), SHA-256
`bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050` (re-hashed, matches).
Theorem source: `ext/kir2026/c68-korenblum-lower/PROOF.md` from my own clone of
willk30/optimization-certificates at `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b`; `shasum -c SHA256SUMS` all OK.
No producer code was imported, run or copied. I read only `../c68_r4/REPORT.md` and the certificate.

## (a) Definition and theorem

**Definition (live `constants/68a.md`, teorth/optimizationproblems, last commit `ad8918c24b`, 2026-11-29), verbatim:**

> Korenblum's maximum principle asserts that there exists a constant $\kappa\in(0,1)$ such that whenever $f,g$ are analytic in $\mathbb{D}$ and
> $\lvert f(z)\rvert\ \le\ \lvert g(z)\rvert \qquad (z\in A(\kappa,1)),$
> one has $\lVert f\rVert_2\le \lVert g\rVert_2$. [...] We define $C_{68}\ :=\ \kappa,$ where $\kappa$ is the largest constant for which this implication holds (often called Korenblum's constant).

with $\lVert f\rVert_2 = (\frac1\pi\int_{\mathbb D}|f|^2dA)^{1/2}$ and $A(c,1)=\{c<|z|<1\}$ (`ext/web/68a.md` lines 1-40).
PROOF.md §1 (lines 12-14) states the same definition (sup of admissible c); a certificate for c gives
$\kappa\ge c$ in the same sense. Recorded range: $0.4505^*\le\kappa<0.6778994$ (68a.md line 42).

**Statement used:** PROOF.md Theorem 6.1 (lines 204-213), with Lemma 6.2 (lines 222-233) for the tails,
Theorem 5.2 (lines 172-183) for $C_{\rm MJ}$, Theorem 3.3 / Lemma 4.1 / Theorem 4.2 for $\tau_0^{(N)}$.
Hypotheses and the certificate fields each constrains:

| Hypothesis (PROOF.md line) | Fields | Candidate |
|---|---|---|
| $c\in[0.25,1)$ (Thm 6.1 l.204; needed by Lemma 4.1 l.106, $a=\pi^2/2L\ge3.55$) | `c` | 0.4519, $a=6.21$: OK |
| $R\in(c^2,1)$; $t_1=c^2<\dots<t_m=R$; $w_j>0$ (l.204-206) | `R`, `atoms[].t,w` | exact checks pass |
| $\eta_1=\delta_1=0$, $\tilde\tau_1^2=1$; $\delta_j=0\Rightarrow\eta_j=0$ (l.206-207) | `atoms[].eta,delta` | pass |
| (MJ) $\tilde\tau_j^2=((\tau_0^{(N)})^{-2}-\eta_j)^{-1}\in(0,1)$ and $\delta_j\le\tilde\tau_j^2C_{\rm MJ}(c,\sqrt{t_j},\eta_j)$ (l.207) | `eta`, `delta`, `N_green`, `c` | 5 bonus atoms; see (b),(c) |
| Tail slope $1-\tau_0^{(N)}(t)^2\ge K_{\rm tail}(1-t)$ on $[R,1)$ (l.208), proved by Lemma 6.2(1) closed form | `K_tail`, `R`, `c` | pass |
| (M0) $\sum w_j\le R$, $\sum w_j(1+\delta_j)\ge R$ (l.209) | `w`, `delta`, `R` | exact pass |
| (M1) all $k\ge1$ (l.210): finite part $k<K_1$, tail by Lemma 6.2(2) $w_m(K_1+1)\ge R$ | `w,t,R,K1` | pass |
| (M2) all $k\ge1$ (l.211): finite part $k<K_2$, tail by Lemma 6.2(3) with $R<R_1<R_2<1$ | `w,t,eta,K_tail,R1,R2,K2` | pass |
| $N\ge1$ (Thm 3.3 l.80, Lemma 4.1 l.106, Thm 4.2 l.130) | `N_green` | 3: OK |

**Changed parameters vs Kir2026 and whether the proof allows them.** Atom count (16 vs 12): Thm 6.1 allows any finite $m$.
$R=999/1000$, $R_1$, $R_2$: same values as Kir2026; any $c^2<R<R_1<R_2<1$ is allowed. $K_1,K_2$: any positive integers,
since the finite range $k<K$ is checked directly and the tail lemma covers $k\ge K$. $N_{\rm green}=3$: any $N\ge1$.
$\eta_j$ (the certificate stores absolute $\eta_j$, ~1e-8 to 1.3e-7, not a multiplier): Thm 5.2 allows any $\eta>0$ with
$\tau_0^{-2}-\eta>1$; checked. **Grid `mj_grid` (80, 500, 6, dR_max 7/5) appears nowhere in PROOF.md.** It is an
implementation parameter of verify_mpfr's lower bound for the infimum $C_{\rm MJ}$. Reading `verify_mpfr.c` lines
915-1443, every grid enters only as a partition: θ-bins cover $[0,\pi]$ (both sides), each bin uses the worst-case
endpoint by monotonicity of $D_A$ in the angle (Lemma 3.1(3)), $R$-cells cover $[R_0-\mathrm{dR_{max}},R_0]$, and
$R\le R_0-\mathrm{dR_{max}}$ is handled by the flat-cap bound (l.1021-1035, valid for any dR_max>0); the $(q,p_3)$ and
$(\alpha_2,\alpha_3)$ boxes are covered with outward interval bounds (l.1161-1386; the coarse check pairs near/far
sides for $\alpha_3\ge0$ and $\alpha_3\le0$ and takes the min, l.1316-1324). So soundness does not depend on the grid sizes, only on
staying inside fixed buffers (see (d)). The analytic proof itself (Thm 3.3, Lemma 4.1, Thm 4.2, Thm 5.2) is
Kir2026's, unrefereed, and unchanged by the candidate. I re-derived Lemma 5.1, Thm 5.2(1), Thm 6.1 and Lemma 6.2(1)-(3) line by line
and found no error. I read but did not re-derive Theorem 3.3's flux argument or the numeric constants in Lemma 4.1.

## (b) My own check of the certificate's inequalities

`src/my_verify.py` is my own code, written from PROOF.md only. Part 1 uses python-flint arb at 200 bits (160 for the moment loop) plus exact `Fraction`s.
Command: `~/dev/open-science/.venv/bin/python -I src/my_verify.py cert/record_0.4519.json --skip-mj 1` (0.9 s).
All 23 checks PASS:
- Structure (exact): $c\in[1/4,1)$, ordering, $t_1=c^2=20421361/10^8$, $t_{16}=R$, $w>0$, $\eta,\delta\ge0$, $\eta_1=\delta_1=0$, $\delta=0\Rightarrow\eta=0$.
- M0 (exact): $\mu([c^2,1])=0.990661874<1$; Case-2 mass $\sum w(1+\delta)+(1-R)=1.0000023091\ge1$.
- K1 tail (exact): $w_{16}(K_1+1)/R=1.0000867$.
- Tail slope: Lemma 6.2(1) bound $0.0316979292\ge K_{\rm tail}=0.0316947594$.
- $\tau_0^{(N)}(t_j)$ from my own $g_A^{(3)}$ series; for bonus atoms $\tilde\tau^2$ is computed from a fixed dyadic $R_{0c}\ge R_0^{(N)}$. This is valid: Thm 5.2 and Lemma 5.1 only use $|\psi|\le\tau_0$, and $\tilde\tau^2_{c}\ge\tilde\tau^2$ makes (M2) stronger.
- M1 for every $1\le k<17515$: min relative margin $+1.760\times10^{-6}$ at $k=8512$.
- M2 for every $1\le k<27333$: min relative margin $+8.632\times10^{-7}$ at $k=5027$.
- K2 tail: ratio $5.759\times10^{-5}<1$.
An exact-rational spot check (`Fraction`) gives M1 relative margins $+6.95\times10^{-3}$ ($k=1$), $+2.309\times10^{-6}$ ($k=2$) and $+1.760\times10^{-6}$ ($k=8512$). These agree with arb.

**Minkowski–Jensen infima (Part 2): NOT independently completed.** I wrote an independent adaptive branch-and-bound
for $C_{\rm MJ}$ (`src/my_verify.py` class `MJ`, functions `bnb`, `run_mj`). It uses:
- arb upper tables of $\cosh D_A^{(3)}$;
- my own θ-bins;
- boxes in $(R,\alpha_2)$ for $m=2$ and $(R,p_2,p_3,\alpha_2,\alpha_3)$ for $m=3$;
- outward-rounded float64.

It did not finish. On atom 5 ($t=0.969373$) the $m=2$ search was still refining after 20 rounds: 2012 open boxes, 47k box evaluations
(`logs/mj_atom5_b.log`), and the open-box count grew ~1.5× per round. The likely cause is that my fixed θ-bins lose more than the
certificate's small slack, so refining $(R,\alpha_2)$ alone cannot close it. A first run at finer settings was killed by its
15-minute cap with no output (`logs/mj_atom5.log`). I stopped it and do not claim any MJ result from my own code.
**For (MJ), $\delta_j\le\tilde\tau_j^2C_{\rm MJ}$ at the 5 bonus atoms, I therefore rely on Kirschenman's unmodified verify_mpfr**
(PASS, min δ margin +5.516e-6). I audited its MJ routine for soundness (verify_mpfr.c l.915-1443; findings in (a) and (d)).
Its $\tilde\tau_j^2$ come out of the same routine. I computed $\tilde\tau_j^2$ independently, and my M2 check passes with my own values.

## (c) Kirschenman's unmodified verifier

Built from my own clone with replay.sh's flags: `cc -O3 -Wall -Wextra -I/opt/homebrew/include verify_mpfr.c -L/opt/homebrew/lib -lmpfr -lgmp -lm -o bin/verify_mpfr`.
On the candidate (`logs/mpfr_record.log`):
`[MPFR-320 PASS] record_0.4519 ... M1_min_rel=+1.760e-06 (k=8512), M2_min_rel=+8.632e-07 (k=5027), K2_tail_ratio=5.759e-05, min_delta_margin=+5.516e-06 [639.38s]`, exit 0, max RSS 4.5 MB.
The moment margins match my arb checker to all printed digits.

Perturbed certificates (`perturbed/`, logs `logs/mpfr_p*.log`):

| Perturbation | verify_mpfr | my checker (part 1) |
|---|---|---|
| p1: raise c to 4520/10000, $t_1$ reset to new $c^2$ | FAIL: K_tail analytic bound (margin −4.284e-05) | FAIL: tail slope, M2 |
| p1b: raise c, keep $t_1$ | FAIL: boundary atom 0 invalid | (not run) |
| p2: atom 2 weight −1% | FAIL: M0 zeroth moment | FAIL: M0b, M1 (k=2) |
| p2b: atom 0 weight −0.1% | FAIL: M0 zeroth moment | (not run) |
| p2c: atom 12 weight −0.1% (passes M0) | FAIL: M1 at k=2 (diff_lo −1.291e-07) | FAIL: M1 at k=2 (exact: rel −3.9e-7) |
| p3: grid coarsened to (28, 96, 6) | FAIL: MJ atom 1, margin −1.480e-04 | n/a (grid is verifier-internal) |
| p3b: grid coarsened to (80, 200, 6) | FAIL: MJ atom 1, margin −2.119e-05 | n/a |
| p4: $\delta$ of atom 1 ×1.0001 | PASS (expected: +2.3e-6 absolute on δ₁ is inside the slack; min δ margin +5.516e-6). This is a too-small perturbation, not a missed rejection | part 1 passes (as expected; δ only enters MJ and M0b) |

## (d) Other checks

- **Buffers.** In verify_mpfr.c, `u_raw[512]`/`u_uniq[512]` (l.968, 982) hold $2+2\lfloor n_{th}/2\rfloor$ entries,
  which is 502 for $n_{th}=500$. That is inside the limit (the hard limit is $n_{th}\le511$; the producer's "≤508" is conservative). `dR_raw[256]` (l.1043)
  holds $\le 1+10+(n_R-1)=90$ entries for $n_R=80$. `q_pts[32]`, `p3_pts[32]` are fixed at ≤16 and ≤13 entries. `MAX_ATOMS 64` ≥ 16. No overflow.
- **Fields outside PROOF.md.** Only `mj_grid` and `name`. `mj_grid` is verifier-internal; see (a). All others map to Thm 6.1 / Lemma 6.2.
  verify_mpfr checks $t_1\ge c^2$ rather than $t_1=c^2$ (l.1489). My checker confirms equality holds here.
- **Rounding.** $c=4519/10000$ exactly, as an exact rational in the JSON. $c^2=20421361/10^8=t_1$ exactly. No decimal rounding enters the claim.
  The claim is $\kappa\ge0.4519$ exactly; 0.4519 vs table 0.4505 is +0.0014.
- **Thin margins (not failures).** Case-2 mass excess 2.3e-6; K1 tail ratio 1.0000867; M2 min rel 8.6e-7; MJ min δ margin
  5.5e-6 (absolute, verify_mpfr). All are positive under outward-rounded interval arithmetic.

## (e) Prior art (read-only, 2026-11-30)

- 68a.md live: lower bound $0.4505^*$ [Kir2026]; last commit `ad8918c24b` (2026-11-29, "consolidate #274, #299, and #439").
- PRs mentioning 68a/Korenblum: #439 closed (folded into #455, merged 2026-11-29), #299 and #274 closed, #239 merged. **No open PR touches a C68 file**
  (`gh pr list --state open` filtered by file path).
- Kir2026 repo head `5ce59e3` (2026-11-29). There are no commits after `b3346b5` under `c68-korenblum-lower/`.
- Nothing at or above 0.4519 found on the table, in open PRs or in the Kir2026 repo. Not searched: arXiv and social media (out of time budget).

## Rubric
- CONTROLS: Positive control: verify_mpfr and my checker both pass the candidate with identical moment margins. Negative controls: 7 of 8 perturbations rejected by verify_mpfr (raise c ×2, lower weight ×3, coarsen grid ×2). The 8th (p4, δ₁ +0.01%) was accepted. Its size, 2.3e-6, is below the reported slack 5.5e-6, so the acceptance is consistent with the slack, not evidence of a bug (`logs/mpfr_p4_delta1_plus_1e-4rel.log`). The theorem's hypotheses are checked, not assumed. The one place I rely on Kirschenman's code (MJ infima) is stated in (b).
- CONTRADICTING: None dropped. The producer's own report of the c=0.4520 segfault (n_th=768) concerns a different file and does not bear on this certificate. Thin margins are listed in (d).
- LABELS: The producer's "PASS" claims were not trusted. I re-hashed the certificate, re-cloned Kir2026 at the pinned commit, rebuilt and ran verify_mpfr, and recomputed every moment in my own code.

## Summary and caveats

Everything I could check independently holds. That covers structure, M0, M1 (k<17515), M2 (k<27333), both tails, the tail slope and the τ₀ values, in my own arb code with margins matching verify_mpfr's.
Kirschenman's unmodified verifier passes the candidate and rejects the perturbations that exceed the certificate's slack. The proof's hypotheses do not depend on the parameters the candidate changed.
The only grid-dependent part is verifier-internal, and I found it sound for any grid inside its buffers. Is this new? Relative to the live table, yes: 0.4519 > 0.4505*. It rests on the same unrefereed theorem as 0.4505*.

Caveats:
1. The MJ infima ($\delta_j\le\tilde\tau_j^2C_{\rm MJ}$, 5 atoms) were checked only by Kirschenman's verify_mpfr (`logs/mpfr_record.log`; code `ext/kir2026/c68-korenblum-lower/verify_mpfr.c:915-1443`). My own branch-and-bound did not converge (`logs/mj_atom5_b.log`, REFEREE.md section (b)). The candidate has one independent MJ check, not two.
2. The analytic theorem is Kir2026's unrefereed PROOF.md (`PROOF.md:19`; asterisk in `ext/web/68a.md:42`). I did not re-derive Theorem 3.3 (`PROOF.md:78-98`) or Lemma 4.1's constants (`PROOF.md:106-127`). The candidate adds no new lemma, so it inherits exactly the 0.4505* status.
3. Margins are thin but positive under rigorous rounding: the K1 tail $w_{16}(K_1+1)/R=1.0000867$ (`cert/record_0.4519.json`, last atom); M2 min rel 8.6e-7 at k=5027; Case-2 mass excess 2.3e-6; MJ δ margin 5.5e-6.
4. The prior-art search covered the table, PRs and the Kir2026 repo only. arXiv and social media were not searched (section (e)).

VERDICT: HOLDS WITH CAVEATS
