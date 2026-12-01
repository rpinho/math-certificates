# Prior Art: C13b (Lebesgue's Universal Covering Constant, Lower Bounds)

Checked: 2026-12-01.

## 1. Live Scoreboard

- **Source:** [constants/13b.md](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/13b.md) on `main` at commit `8a8e5dcb30960214023bb6597c82504662cbc988`.
- **Current best lower bound on the live table:** **$C_{13b} > 16729/20000 = 0.83645^*$** by **[Kir2026]** (Will Kirschenman, `willk30`, PR #435, merged 29 Nov 2026; commit `c6c6d4ebd679498c44b696d068f20d947310f642` of [willk30/optimization-certificates](https://github.com/willk30/optimization-certificates/tree/c6c6d4ebd679498c44b696d068f20d947310f642/c13b-lower)).
- **Earlier lower-bound rows on the table:** $\pi/4$ (Trivial), $0.8257$ and $0.8271$ (`[Elek1994]`), $0.832$ (`[BS2005]`), and $0.8344^*$ (`[M2026]`, added in PR #314).
- **Open pull requests:** All 10 open pull requests on teorth/optimizationproblems were checked on 2026-12-01; none touch `constants/13b.md`.

## 2. Unlisted Public Preprint: T. S. Tomar (2026)

- **Preprint:** T. S. Tomar, *A lower bound of 0.8366 for Lebesgue's universal covering problem*, Zenodo concept DOI [10.5281/zenodo.23509970](https://doi.org/10.5281/zenodo.23509970), version 10 (record `24644666`, published 28 Nov 2026; not listed on `constants/13b.md`). The title and bound `0.8366` first appear in version 3 (record `23533588`, 21 Oct 2026); versions 1-2 (20 Oct 2026) claimed `0.836`. The repository includes Lean 4 proofs of `0.8366` checked in Lean's kernel.
- **Code repository:** [tejasvi/lebesgue-cover-bound](https://github.com/tejasvi/lebesgue-cover-bound/tree/10af98606c98ca9ffd0d9f402cae1e2efe74b792) (tag `v9`, commit `10af98606c98ca9ffd0d9f402cae1e2efe74b792`).
- **Claim:** $M(D, B_3, B_5, B_7, B_9) \ge 0.8366$.

## 3. Summary Comparison

- Candidate bound packaged here: **`8367/10000 = 0.83670`**.
- Margin above `[Kir2026]` (`16729/20000 = 0.83645*` on the table): **`1/4000 = 0.00025`**.
- Margin above Tomar's unlisted `0.8366` claim: **`1/10000 = 0.00010`**.
- No public paper, preprint, repository, or open pull request was found at or above `8367/10000 = 0.83670`.
