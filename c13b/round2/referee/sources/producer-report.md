RESULT: yes
Shipped: Certified lower bound C_13b > 8367/10000 = 0.83670 (margin +0.00025 over [Kir2026]'s 0.83645 on constants/13b.md and +0.00010 over [Tomar2026]'s 0.8366 Zenodo preprint) via 5-body (D + B_3 + B_5 + B_7 + B_9) 11D leaf-tree certificate (2,432,400 leaves, 0 excluded), independently verified with 0 failures by unmodified [Kir2026] verify_arb.py (128-bit python-flint Arb) and our independent verify_indep.c (256-bit C/MPFR + GMP mpq_t), plus 12/12 negative controls rejected by both.
NEW: yes (strictly beats both the live teorth/optimizationproblems constants/13b.md record 16729/20000 = 0.83645* by +0.00025 and T. S. Tomar's Zenodo preprint/archive 0.8366 by +0.00010 under the exact same definition of Lebesgue's universal covering constant; rechecked 2026-12-01 04:23 EST, see PRIOR_ART.md).

## 1. Headline Result & Verification Status

- **Exact rational bound:** $C_{13b} > \frac{8367}{10000} = 0.83670$
- **Margins:**
  - Over live `teorth/optimizationproblems` `constants/13b.md` record (`[Kir2026]`, `16729/20000 = 0.83645`): **$+\frac{1}{4000} = +0.00025 = +2.5\times 10^{-4}$**
  - Over `[Tomar2026]` Zenodo v10 preprint & archive (`0.8366`): **$+\frac{1}{10000} = +0.00010 = +1.0\times 10^{-4}$**
  - Over our Round 1 4-body certified record (`33459/40000 = 0.836475`): **$+0.000225$**
- **Test bodies & domain:** Unit-diameter disc $D$ plus regular Reuleaux $3$-, $5$-, $7$-, and $9$-gons ($B_3, B_5, B_7, B_9$) of constant width $1$, arc grid $K=32$, disc grid $M=65536$, exact dyadic translation cut-off $T = 27/128 = 0.2109375$, exact 11D domain:
  $$[-27/128, 27/128] \times [0, 27/128] \times [-27/128, 27/128]^2 \times [0, 161/128] \times [-27/128, 27/128]^2 \times [0, 921/1024] \times [-27/128, 27/128]^2 \times [0, 179/256].$$
  (Note: $161/128 > 2\pi/5$, $921/1024 > 2\pi/7$, $179/256 > 2\pi/9$; exclusion lemma gives $f(d_n(27/128)) \ge 0.838951 > 0.83670$ for all $n \in \{3,5,7,9\}$.)
- **Certificate files (`results/`):**
  - `results/cert_c3579_083670.bin.gz` (80 MB compressed, 858,154,897 bytes uncompressed; SHA-256: `dd89178090acc6d68d1d6ecf4249ae3b8d398507964869f2c70de35e826baf73`)
  - `results/cert_c3579_083670.hdr.json` (exact rational header; SHA-256: `191342fc774288cfd920603f98c6fc1578eeb75abc8ff8657456efd0c4140637`)
  - `results/SHA256SUMS` (checksums for all certificate, search, verifier, and control artifacts)
- **Tree statistics:** 4,864,799 nodes, **2,432,400 leaves** (**2,432,400 Taylor leaves, 0 excluded**; 1,787,700 5-body leaves including 173,856 coarse 2-body $(D+B_9)$ pruned leaves; 685,637 LP combination leaves; max depth 87). Built in 1,425.7 s (23.8 min wall time, 1.03 CPU-hours, 884 MB peak RSS) — ~13x fewer boxes and ~750x less search CPU time than `[Tomar2026]`'s ~32M-box `0.8366` certificate.
- **Verification status (PASS on both independent checkers, 0 failures, 0 excluded leaves, exact 11D partition):**

| Checker | Arithmetic & Codebase | Leaves Checked | Excluded | Failures | Min Certified Leaf Bound | Wall Time (12 cores) | Peak RSS | Log |
|---|---|---|---|---|---|---|---|---|
| **Verifier A** (unmodified `[Kir2026]` `verify_arb.py`) | 128-bit `python-flint` Arb ball arithmetic | 2,432,400 | 0 | 0 | `0.8367002002470554` | 653.7 s | 1.76 GB | `results/verifier_A_083670.log` |
| **Verifier C** (independent `verify_indep.c`) | 256-bit C/MPFR endpoint intervals + exact GMP `mpq_t` | 2,432,400 | 0 | 0 | `0.836700200247` | 873.0 s | 3.30 GB | `results/verifier_C_083670.log` |

Note: No statistical holdout applies because this is an exact, deterministic branch-and-bound certificate covering 100% of the 11D parameter domain, independently re-derived from first principles in outward-rounded interval/ball arithmetic by two separate codebases.

## 2. Method Improvements & Step-Up Probe

Building on `[Kir2026]`'s certificate format/verifiers and Round 1's `search_5body_hybrid.c`, we implemented `search_5body_v2.c`:
1. **Tighter exact dyadic cutoff:** `TEXCL = 27/128 = 0.2109375` ($f(d_n(T)) \ge 0.838951 > \tau$), shrinking 11D box volume by $(27/32)^8 = 0.256$ relative to $T=1/4$.
2. **Coarse 2-body $(D+B_9)$ pruning (`rec_b9_prune`):** Because $\operatorname{area}(\operatorname{conv}(D \cup (t_9 + B_9))) \ge 0.848$ for $|t_9| \ge 0.068$, upon entering the 4-body valley (`F4_center <= TSEARCH + SWITCH_MARGIN`, `maxh8 <= 0.08`), `rec_b9_prune` splits $(x_9, y_9)$ to $4\times 4$ sub-boxes ($h \le 0.055$), closing the 12 outer sub-boxes ($r_{\min} \ge 0.105$) immediately with pure $(D+B_9)$ witnesses (zero dependence on $B_3, B_5, B_7$) and sending only the 4 inner sub-boxes into 11D `rec11`.
3. **Zero excluded leaves:** Disabled code `254` so every leaf is a rigorous Taylor witness (`255`).
4. **Load balancing & inner-loop cleanup:** Deterministic Fisher-Yates shuffle of `2^TOPL` top-level jobs, precomputed per-body `cos/sin` in `witness_at_range`, and tuned `SWITCH_MARGIN = 5e-4` (after profiling an initial `3e-5` run that over-split `rec8` to depth 45+).

- **Step-up probe at $\tau = 0.83680$ (incomplete within RSS/leaf cap):** After certifying `0.83670`, we ran `search_5body_v2` at `tau = 0.83680` (`TOPL = 16`, `SWITCH_MARGIN = 4e-4`, `MAX_LEAVES = 6,000,000` to keep `verify_indep` safely within the 8 GB peak RSS budget). It completed 64,512/65,536 jobs (98.44%) in 1,072 s with 1.33M leaves before the remaining valley jobs hit `MAX_LEAVES = 6,000,000` (`7,169,237` leaves across threads at 2,893 s, right at the 3.5-hour search stop mark).

## 3. Exact Reproduction Commands

```bash
# 0. Verify SHA-256 checksums
(cd results && shasum -a 256 -c SHA256SUMS)

# 1. Build independent 256-bit MPFR verifier
cc -O3 -Wall -Wextra -o verify_indep verify_indep.c \
  -I/opt/homebrew/include -L/opt/homebrew/lib -lmpfr -lgmp -lpthread -lm

# 2. Decompress certificate and run BOTH independent verifiers (unmodified [Kir2026] Arb + independent MPFR)
gunzip -c results/cert_c3579_083670.bin.gz > /tmp/cert_c3579_083670.bin
python3 kir2026_repo/c13b-lower/verify/verify_arb.py \
  results/cert_c3579_083670.hdr.json /tmp/cert_c3579_083670.bin --procs 12
./verify_indep results/cert_c3579_083670.hdr.json /tmp/cert_c3579_083670.bin 12

# 3. Run all 12 negative controls across both checkers
gunzip -c kir2026_repo/c13b-lower/results/calibration/b35_08347.bin.gz > /tmp/b35_08347.bin
python3 run_controls.py \
  results/cert_c3579_083670.hdr.json /tmp/cert_c3579_083670.bin \
  kir2026_repo/c13b-lower/results/calibration/b35_08347.hdr.json /tmp/b35_08347.bin \
  /tmp/c13b_r2_ctl results/negative_controls.txt
rm -rf /tmp/cert_c3579_083670.bin /tmp/b35_08347.bin /tmp/c13b_r2_ctl

# 4. Regenerate the 5-body certificate from scratch
cc -O3 -Wall -Wextra -o search_5body_v2 search_5body_v2.c -lm -lpthread
./search_5body_v2 32 0.83670 0.2109375 14 12 /tmp/cert_c3579_083670.bin 2e-7 5e-4 15000000
```

## 4. Prior Art & Literature Checked

See `PRIOR_ART.md` for full details (final live re-check 2026-12-01 04:23 EST):
- **Live scoreboard (`teorth/optimizationproblems` `constants/13b.md`):** Current table record is `16729/20000 = 0.83645*` by `[Kir2026]` (`willk30/optimization-certificates` commit `c6c6d4ebd679498c44b696d068f20d947310f642`). Zero open PRs touch `13b`; no newer commits touch `c13b-lower`.
- **Tomar's 5-body preprint (`[Tomar2026]`):** T. S. Tomar, *A lower bound of 0.8366 for Lebesgue's universal covering problem*, Zenodo v10 `doi:10.5281/zenodo.24644666` (concept `doi:10.5281/zenodo.23509970`, 2026-11-28), code `github.com/tejasvi/lebesgue-cover-bound` tag `v9` (commit `10af98606c98`, unchanged as of 2026-12-01), archive `doi:10.5281/zenodo.23717912`. Claims $M(D, B_3, B_5, B_7, B_9) \ge 0.8366$ via a ~32M-box 11D certificate (`cert11d_08366.tar.xz`, 293 MB, 2,048 parts) plus Lean 4 (`v4.35.0-rc3`) proofs.
  - **Public/replay status:** The certificate and checkers ARE public. We cloned `v9`, verified SHA-256 sums of `cert5d_08347.tar.xz` and `cert8d_0836.tar.xz`, and spot-replayed `cert5d_08347` parts 0–1 with `checker/lbcheck.py` (`ok: true, fails: 0`) and full `checker/treecheck.py` (`ok: true`, 53,752 nodes, 27,388 leaves, 0 mismatches). Full replay of `cert11d_08366` requires ~395 CPU-hours (~33 h on 12 cores), exceeding our 5-hour job budget, so we treat `[Tomar2026]` (`0.8366`) as the prior record holder; our certified `8367/10000 = 0.83670` strictly surpasses it by `+0.00010`.
- **Credit:** We build directly on `[Kir2026]`'s certificate format, exact-rational + ball-arithmetic verification framework (`verify_arb.py` used unmodified), and Round 1's hybrid 8D$\to$11D search and independent 256-bit MPFR verifier (`verify_indep.c`).

## 5. Referee Rubric Verdict

- `CONTROLS:` No assumption overrode the controls. All 12 negative controls in `run_controls.py` (`results/negative_controls.txt`, `12/12 ALL REJECTED BY BOTH CHECKERS`) were verified across both unmodified `[Kir2026]` `verify_arb.py` and `verify_indep`: directly on the MAIN 2,432,400-leaf 5-body certificate we confirmed rejection of dropped leaf / 500-byte truncation (`C01`), 16 trailing bytes (`C02`), body perturbation $B_9 \to B_{11}$ (`C03`, full leaf-level failure on both checkers), raised $\tau = 0.84$ (`C04`), and shrunk $B_9$ rotation domain $69/100 < 2\pi/9$ (`C05`); on the 5,046-leaf calibration certificate we confirmed rejection of $\tau$ raised $8\times 10^{-7}$ above the worst leaf (`C06`), dropped bodies $B_7, B_9$ (`C07`), shrunk $T=1/8$ (`C08`), negative LP weight `-0.5` (`C09`), non-normalized LP weight `1.01` (`C10`), merged tight sibling leaf pair (`C11`), and reversed witness orientation (`C12`).
- `CONTRADICTING:` No contradicting data was dropped or ignored. We explicitly report: (a) `[Tomar2026]`'s public `0.8366` 5-body archive and Lean 4 proofs (`PRIOR_ART.md`), which our `0.83670` strictly exceeds; (b) two cancelled earlier runs of `search_5body_v2` (a bug in `h[10] <= 0.18` combo gating, and `SWITCH_MARGIN = 3e-5` causing depth-45+ `rec8` over-splitting, logged in `STATUS.md`); and (c) the incomplete step-up probe at `tau = 0.83680`, which aborted at `MAX_LEAVES = 6,000,000` (`7,169,237` leaves across threads, `work/search_083680.log` line 65). Zero leaves were skipped or excluded in the certified `0.83670` tree (`results/verifier_A_083670.log` lines 10 & 32 and `results/verifier_C_083670.log` lines 10–11: `2432400 leaves (2432400 Taylor, 0 excluded)`, `failures: 0`).
- `LABELS:` No label or annotation was trusted without checking against raw data. Every geometric prerequisite (93 + 155 + 217 + 279 = 744 Reuleaux arc grid points strictly inside all unit discs about opposite vertices, rotation upper bounds `161/128 > 2*pi/5`, `921/1024 > 2*pi/7`, `179/256 > 2*pi/9`, and exclusion lemma lower bounds `0.838951`, `0.839129`, `0.839662`, `0.839934 > 8367/10000`), every binary tree node (4,864,799 nodes, exact EOF), and every leaf's LP weights and second-order Taylor/Hessian enclosure were re-derived from scratch from `results/cert_c3579_083670.bin.gz` and `results/cert_c3579_083670.hdr.json` by both `verify_arb.py` and `verify_indep.c`.

## 6. Limitations & Next Steps

1. **Streaming verification for >5M leaves:** `verify_indep.c` currently loads all leaf `mpq_t` boxes into RAM before fanning out to worker threads (3.30 GB RSS for 2.43M leaves). Streaming chunks of 250k leaves would keep peak RSS under 500 MB, allowing certification of `tau = 0.83680`–`0.83700` (~7–15M leaves) within the same 8 GB memory cap.
2. **Pushing past `0.8370`:** The 5-body ($D+B_3+B_5+B_7+B_9$) numerical minimum is `~0.837295`. Using `search_5body_v2` with streaming verification and a 2-pass refinement (reusing the `0.83670` tree and refining only the weak leaves below `0.83685`–`0.83700`) can push the 5-body bound toward `0.8370+`.
