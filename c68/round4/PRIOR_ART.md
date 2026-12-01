# Prior Art for Korenblum's Constant ($C_{68}$)

Checked on **2026-11-30**.

## 1. Live Scoreboard (`teorth/optimizationproblems`)

- Source: [constants/68a.md](https://github.com/teorth/optimizationproblems/blob/8a8e5dcb30960214023bb6597c82504662cbc988/constants/68a.md) on `main` at commit `8a8e5dcb30960214023bb6597c82504662cbc988` (checked 2026-11-30).
- Open PRs touching `68a`: **0** (all 3 open PRs in `teorth/optimizationproblems` were checked by file list on 2026-11-30; none touches `constants/68a.md` or mentions Korenblum / 68a).
- Recorded range on `main`: $0.4505^{*} \le \kappa < 0.6778994$.
- Lower-bound history on `constants/68a.md`:
  - `0.28185` — Chunjie Wang (`[Wang2011]`, *JMAA* 373, 393–398).
  - `0.3554` — Chunjie Wang (`[Wang2025]`, *Proc. AMS* 153, 1209–1214).
  - `0.4263` — Frank Wikström (`[Wik2026]`, [arXiv:2607.17748](https://arxiv.org/abs/2607.17748); strongest unasterisked lower bound).
  - `0.432*` (`54/125`) — Ricardo Pinho (`[Pin2026]`, PR #239, 19 Oct 2026).
  - `0.446*` (`223/500`) — V. Patankar (`[Pat2026]`, PR #274, 26 Oct 2026; replayed by A. Canli `[Can2026]`).
  - `0.447*` (`447/1000`) — Ricardo Pinho (`[Pin2026b]`, PR #299, 4 Nov 2026).
  - `901/2000 = 0.4505*` — Will Kirschenman (`[Kir2026]`, PR #439, consolidated in PR #455 merged 2026-11-29).

## 2. Public Code and Pinned Baseline

- Repository: [willk30/optimization-certificates](https://github.com/willk30/optimization-certificates/tree/b3346b5b39db17316d0fc4bc799b99a8bc1ef86b/c68-korenblum-lower)
- Pinned commit: `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b` (2026-11-27, latest commit touching `c68-korenblum-lower/`).
- Baseline reproduction: In the producer run (`../c68_r4`), Kirschenman's unmodified `./replay.sh` passed all 4 historical/baseline certificates (`0.4263`, `0.432`, `0.446`, `0.4505`) and 12/12 negative controls (`SHA256SUMS` OK). In this release package, Kirschenman's unmodified `verify_mpfr` compiled from commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b` is replayed directly on `certificates/record_0.4519.json` and on the 12 negative controls.

## 3. Novelty Status

No public bound at or above `4519/10000 = 0.4519` was found on `teorth/optimizationproblems` (`main` or open PRs) or in `willk30/optimization-certificates` as of 2026-11-30. The candidate beats `[Kir2026]`'s `901/2000 = 0.4505*` by `+7/5000 = +0.0014` under the same definition and the same unrefereed `[Kir2026]` theorem.
