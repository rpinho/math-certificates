# Referee report: candidate C13b > 8367/10000 = 0.83670 (math_c13bref1_1201)

Certificate under review: `../c13b_r2/results/cert_c3579_083670.bin.gz` (SHA-256 dd891780…af73, matches the spec) and
`cert_c3579_083670.hdr.json` (SHA-256 191342fc…0637, matches). Decompressed to `data/cert.bin` (858,154,897 bytes).
Producer: gemini-4-neon-medium. I did not open, import, run or copy anything the producer wrote apart from REPORT.md,
PRIOR_ART.md and the two data files.

## (a) Definition, theorem and the lemmas the certificate relies on

**Definition** (live `constants/13b.md`, fetched 2026-12-01 and copied to `prior/13b.md`), verbatim:

> $C_{13b} = a$ is the infimal area of a convex planar set $\Omega$ that can cover a congruent copy of every convex planar set of diameter $1$.

Lower-bound rows, verbatim:

> | $0.8344$* | [M2026] | Abstract: "every convex universal cover has area at least 0.8344". arXiv preprint v2 (v1 31 August 2026). |
> | $0.83645$* | [Kir2026] | Computer assisted ($\operatorname{area}(\Omega) > 16729/20000 = 0.83645$; numerical minimum $\approx 0.836491$ for these four bodies). Disc plus regular Reuleaux $3$-, $5$-, and $7$-gons of diameter $1$ over an $8$-dimensional translation/rotation box, … |

(The earlier rows are π/4, 0.8257, 0.8271 [Elek1994] and 0.832 [BS2005].)

**Theorem chain** (Kirschenman's PROOF.md §1–7, re-read and re-derived for five bodies and T = 27/128):

1. *Test bodies.* D (radius 1/2) and B_n = ∩_k D̄(V_k, 1), with V_k = ρ_n(cos 2πk/n, sin 2πk/n), ρ_n = 1/(2cos(π/2n)), n = 3, 5, 7, 9.
   Lemma 1.1 (|V_k − V_l| = 2ρ_n sin(πd/n) ≤ 2ρ_n cos(π/2n) = 1) and Lemma 1.2 (diam B_n = 1, via the support-cone argument) are
   proved for every odd n ≥ 3. Nothing in them depends on n ≤ 7, so they hold for B_9. All five bodies are convex with
   diameter exactly 1, so they are admissible sets in the definition.
2. *Hull reduction.* Ω convex and containing congruent copies of all five gives area Ω ≥ area conv(copies). Each B_n is
   symmetric in the x-axis, so every congruent copy (including orientation-reversing ones) is t + R_ψ B_n. Moving the copy of D to D
   and rotating about O (D is invariant) sets B_3's angle to 0. Reflecting in the x-axis, which fixes D and B_3(t,0) up to t ↦ σt,
   gives y_3 ≥ 0. R_{2π/n} B_n = B_n reduces φ_n to [0, 2π/n]. So area Ω ≥ A(p) = area conv(D ∪ B_3(t_3,0) ∪ ⋃_{n=5,7,9} B_n(t_n, φ_n))
   for some p in y_3 ≥ 0, φ_n ∈ [0, 2π/n]. *Certificate fields constrained:* `bodies` (the body list and the parameter layout
   "body0:(x,y); body b>0:(x,y,phi)" with B_3 first and unrotated), `domain` (rows 1, 4, 7, 10 must start at 0).
3. *Rotation domains, exact.* Using only π < 22/7 (Archimedes; 22/7 − π = ∫₀¹ x⁴(1−x)⁴/(1+x²) dx > 0):
   - 161/128 − 2·(22/7)/5 = 161/128 − 44/35 = 3/4480 > 0, so 161/128 > 2π/5;
   - 921/1024 − 44/49 = 73/50176 > 0, so 921/1024 > 2π/7;
   - 179/256 − 44/63 = 13/16128 > 0, so 179/256 > 2π/9.
   (My checker computes these differences in `Fraction` and also checks each in arb.) *Field:* `domain` rows 4, 7, 10 upper ends.
4. *Translation cut-off (exclusion lemma).* Kirschenman's Lemma 2.2 is stated for T = 1/4 and n ≤ 7, but its proof does not use
   either. The corners of t + R_φ B_n are t + ρ_n u_k, with the u_k at angles φ + 2πk/n, so some u_k is within π/n of t. Then
   |t + ρ_n u_k|² ≥ |t|² + ρ_n² + 2ρ_n|t|cos(π/n), which increases in |t| because cos(π/n) > 0. That corner lies in the hull, so
   A(p) ≥ f(d) by Lemma 2.1, with f(d) = ¼(π − arccos(1/2d)) + ½√(d² − ¼) for d ≥ ½. I re-derived Lemma 2.1: a sector of angle
   2π − 2arccos(1/2d) gives ¼(π − arccos(1/2d)), two right triangles with legs ½ and √(d² − ¼) give ½√(d² − ¼), and
   f'(d) = √(d² − ¼)/(2d) > 0. Here d ≥ ρ_n > ½. Any point outside the box has some |coordinate of t_b| > T, so |t_b| > T and
   A(p) ≥ f(d_n(T)) with d_n(T)² = T² + ρ_n² + 2ρ_nT cos(π/n). **The argument therefore carries over to T = 27/128 and to B_9.**
   The only numerical hypothesis left is f(d_n(27/128)) > τ for n = 3, 5, 7, 9. My checker proves it in 128-bit arb:
   0.838951818719, 0.839129119053, 0.839662110581, 0.839934027671 (each ± < 5e-13), all > 0.8367 (smallest margin 0.00225, at n = 3).
   This matches the producer's 0.838951. *Fields:* `texcl`, `tau`, `bodies`, and `domain` (every translation row must equal
   [−T, T], or [0, T] for y_3).
5. *Leaf lemmas* (star polygon 3.1, validity on a box 3.2, angle test 3.3, convex combination 3.4, Taylor bound 4.1). I re-derived
   each one. In 3.3, θ ≤ (π/2)sin θ on (0, π/2] by concavity, and θ < π otherwise. In 4.1, the minimum over |δ| ≤ h of gδ + aδ²
   is the stated piecewise value. The same-body identity (t+Ra)×(t+Rb) = a×b + t×R(b−a) holds, and so do the Hessian entries
   ∂x∂φ = ½(Rw)_x, ∂y∂φ = ½(Rw)_y, ∂φφ = −½ t×Rw. For cross-body edges, ∂_k∂_l E = ½ X_k × Y_l and ∂φφ E = ½(−Rq)×Y.
   None of these depends on the number of bodies. *Fields:* `KG` and `MD` (grid points; membership is proved for every arc point:
   93 + 155 + 217 + 279 = 744), and per leaf the weights λ, the item indices and the run lengths.
6. *Sub-body witnesses.* A witness is any cyclic list of points that lie in the placed bodies, so its vertices lie in
   K(p) ⊇ conv(D ∪ B_9(t_9, φ_9)). A witness that uses only D and B_9 points (or any subset of the bodies) is therefore an
   instance of the same Lemma 3.2 bound: F_W(p) ≤ area conv(the bodies it uses) ≤ A(p). Its gradient and Hessian are zero in the
   unused coordinates, so the box width there costs nothing. No extra lemma is needed. The producer's "D+B9 coarse pruning"
   is just this.
7. *Assembly.* Every p lies outside the box (A ≥ 0.83895 > τ) or in exactly one leaf box (L(B) > τ). There are finitely many
   leaves, so area Ω ≥ min(0.83895, min_B L(B)) > τ for every admissible Ω, and therefore C13b > τ strictly.

The header field `search_stats` is not used by any lemma. Its `nodes: 4862904` cannot be the tree's node count: a full
binary tree with L leaves has exactly 2L − 1 nodes, which here is 4,864,799. That is the count both walks report (section b).
It is a wrong metadata number. It does not affect soundness.

## (b) My own interval checker on the full certificate

`referee_check.py` (sha256 prefix af2d16165231c93b) is written from (a). It uses no producer code. I read Kirschenman's
`verify_arb.py` only for the binary layout: magic `C13BCERT`, preorder, node byte k < NP splits coordinate k at its midpoint
(low half first), 254 is an excluded leaf, 255 is a Taylor leaf followed by `nw`, then per witness λ (binary64), a u16 item count
and int32 items (≥ 0 is a point id; < 0 is a disc run a = −1−v followed by int32 m). Arithmetic: `Fraction` for every box,
weight, τ, T, domain and volume. λ is decoded from its IEEE bit pattern into an exact dyadic, so no float is created.
python-flint arb at 128 bits handles π, cos, sin and sqrt. No float literals, float() or math.* calls
(`grep -n "float\|math\.\|[0-9]\.[0-9]" referee_check.py` matches only comments). Each leaf check implements Lemmas 3.2, 3.3, 3.4 and 4.1:
it checks cross-product positivity over the whole box, the centre angle test, λ ≥ 0 and Σλ ≤ 1 exactly, and the Taylor bound.
The Hessian is stored sparsely. Ambiguous branches fall back to valid lower bounds (−G²/4a when a > 0, else −Gh + min(a,0)h²).

Command: `nice -n 10 python3 -I referee_check.py data/hdr.json data/cert.bin --procs 6`
(log `logs/referee_main.log`, 836 s, parent RSS 0.87 GB). Results:

| check | result |
|---|---|
| global: arc grid points in B_n | B3 93, B5 155, B7 217, B9 279, all proved |
| global: rotation ranges (exact via π < 22/7, and arb) | 3/4480, 73/50176, 13/16128 > 0 |
| global: cut-off lemma at T = 27/128 | 0.838951818719 (n=3) … 0.839934027671 (n=9), all > τ |
| tree | **4,864,799 nodes, 2,432,400 leaves (all Taylor, 0 excluded)**, max depth 87, max per-coordinate level 11, no trailing bytes |
| partition | binary midpoint splits from the header box, so the leaves tile it with no overlaps (interiors disjoint) and no gaps; independent exact check Σ 2^(−depth) = 1 holds |
| leaves checked / failures | 2,432,400 / **0** |
| min certified leaf lower bound | **0.8367002002470554** (exact dyadic in log), margin over τ 2.0025e-7, at payload offset 119,255,807 |
| producer's figure | 0.8367002002 (REPORT), the same to all printed digits |

Node count: 4,864,799 = 2·2,432,400 − 1, as the REPORT says. The header's `search_stats.nodes = 4,862,904` is
wrong by 1,895. It is unused metadata (see (a)).

**Bodies used per leaf** (union over the leaf's witnesses), from the log:

| bodies | leaves |
|---|---|
| D+B3+B5+B7+B9 | 1,612,897 |
| D+B3+B5+B7 (no B9) | 630,855 |
| **D+B9 only** | **173,856**, the producer's figure exactly |
| B3+B5+B7 (no D) | 5,340 |
| D+B3+B5 | 4,961 |
| D+B3+B7 | 3,088 |
| B3+B5+B7+B9 (no D) | 736 |
| D+B5+B7 | 437 |
| D+B3+B5+B9 | 205 |
| D+B3 / D+B5 / D+B3+B7+B9 / D+B7 | 15 / 3 / 6 / 1 |

Witnesses per leaf: 1 in 1,877,376 leaves, 2 to 8 in the rest. Every such sub-body witness is a valid lower bound by (a)6. Its
vertices are points of placed bodies, so its shoelace bound is at most the area of the full hull. The checker applies the same
lemma to these leaves and they pass. The REPORT's breakdown ("1,787,700 5-body leaves including 173,856 2-body") does not
describe the certificate. Only 1,612,897 leaves use all five bodies, 644,700 never use B9, and 174,803 use B9 without all five (173,856 + 736 + 205 + 6). These add up to 2,432,400. This is a
description error with no effect on soundness.

## (c) Kirschenman's unmodified verifiers (fresh clone, c6c6d4ebd679498c44b696d068f20d947310f642)

`git clone https://github.com/willk30/optimization-certificates kir/repo; git checkout c6c6d4e`. Repo SHA256SUMS: OK.
Both verifiers read the body list and the parameter layout from the header. `verify_arb.py` setup() builds `pidx` from
`hdr['bodies']`. `verify_mpfr.c` read_header() parses `"bodies"` and builds `PK[b]` with MAXNP 16. Both printed
"bodies [3, 5, 7, 9]" / "bodies 3 5 7 9" and checked B_9's 279 arc points, the B_9 cut-off constant and the 11-D domain.

| verifier | command | result |
|---|---|---|
| A, Arb 128-bit | `python -I kir/repo/c13b-lower/verify/verify_arb.py data/hdr.json data/cert.bin --procs 6` | **PASS**: 4,864,799 nodes, 2,432,400 leaves, 0 failures, min 0.8367002002470554, 915.9 s (`logs/kir_arb_main.log`) |
| B, MPFR 160-bit | `cc -O2 … verify_mpfr.c -lmpfr -lgmp -lpthread` (as replay.sh); `kir/verify_mpfr data/hdr.json data/cert.bin 6` | **PASS**: 2,432,400 leaves, 0 failures, min 0.836700200247, 1,617 s, RSS 1.14 GB (`logs/kir_mpfr_main.log`) |

**Perturbations** (`perturb.py`, `run_ptb.sh`, summary `logs/ptb_summary.txt`). My checker ran with `--stop-on-fail`. verify_arb
ran for 180 s and was then stopped: once its progress line reports failures > 0 it cannot return PASS, and P3 also fails its
global check, which forces FAIL. verify_mpfr ran on P1 only, because a full MPFR run takes 27 min and its output is buffered
until exit.

| perturbation | my checker | verify_arb | verify_mpfr |
|---|---|---|---|
| P1: drop leaf #1,000,000 (620 bytes deleted) | FAIL: misaligned tree, first bad leaf "cross product not positive on box" at offset 352,105,572 | REJECT "malformed certificate: truncated tree" | REJECT "malformed certificate tree" |
| P2: τ raised to 0.8368 (523/625) | FAIL: "bound 0.836745887 not > tau" | 28,646 failures in the first 243,400 leaves | not run |
| P3: B9 rotation domain [0, 89/128] < 2π/9 | FAIL: "rotation range body 9" (exact difference negative) | "FAIL domain phi body 9" (plus leaf failures) | not run |
| P4: body B9 → B11 in the header | FAIL: "centre cross product not > 0" | 202,674 failures in the first 243,400 leaves | not run |

## (d) Prior art (read-only, details in PRIOR_ART.md)

- Live table, last commit on 13b.md 6293c2b (2026-11-27): best lower bound 0.83645* [Kir2026].
- PRs touching 13b: #435 MERGED 2026-11-29 (Kir2026 row), #314 MERGED 2026-11-22, #223 CLOSED, #136 MERGED. No open PR touches 13b.
- Tomar: concept DOI 10.5281/zenodo.23509970 resolves to version "10" (record 24644666, published 2026-11-28). Its claim is
  still 0.8366. GitHub tejasvi/lebesgue-cover-bound: latest tag v9 = 10af98606c98 (2026-10-28), no newer commits.
- arXiv (abstract search, newest first) and GitHub repo search: nothing at or above 0.83670.
- So 8367/10000 is above the table's 0.83645 by 0.00025, and above Tomar's unlisted 0.8366 by 0.0001. It uses Tomar's body set
  (D, B3, B5, B7, B9) and Kirschenman's method, certificate format and verifiers, and those two should be credited.
  Novelty in the rule-3 sense: yes, a printed number beaten under the same definition.

## Referee questions

- `CONTROLS:` No assumption overrode the controls. All four perturbations (logs/ptb_summary.txt, 9 lines) were rejected by
  every verifier that ran on them. The unperturbed certificate passed all three verifiers (0 failures each, logs above).
- `CONTRADICTING:` Nothing contradicting was dropped. Two discrepancies are reported above: the header node count
  (4,862,904 vs the walked 4,864,799) and the REPORT's leaf-type breakdown (1,787,700 vs 1,612,897 five-body leaves). Neither
  bears on validity. Every leaf was checked, with no sampling (2,432,400 of 2,432,400 in each of the three verifiers).
- `LABELS:` No label was trusted unchecked. Header `bodies`, `domain`, `texcl` and `tau` were each re-checked from the raw
  definition: the domain rows by exact equality, the rotation ranges via π < 22/7, the cut-off in arb. `search_stats` was
  compared with my walk and found wrong in one field. The "D+B9 only" label was checked per leaf against the decoded witness
  items (173,856 leaves).

## Limits

- My checker implements the same bound (PROOF.md Lemmas 3.1–4.1) as Kirschenman's verifiers. It is an independent
  implementation, not an independent proof method. I re-derived each lemma by hand ((a)5), and I found no gap that applies to
  5 bodies or to T = 27/128.
- verify_mpfr was not run on P2–P4 (cost and buffered output). verify_arb was stopped after 180 s on P2–P4; failures were
  already above 0.
- The per-leaf margin is small (2.0e-7). All three verifiers decide it with outward rounding at 128 or 160 bits, so it is
  rigorous; the leaf bounds agree to 1e-12.

VERDICT: HOLDS
