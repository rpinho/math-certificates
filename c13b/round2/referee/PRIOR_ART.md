# PRIOR_ART.md: C13b lower bound (read-only check, 2026-12-01 ~05:40 local)

1. **Live table**: https://raw.githubusercontent.com/teorth/optimizationproblems/main/constants/13b.md (copy: prior/13b.md).
   Last commit touching it: 6293c2b96d (2026-11-27, "13b: add improved lower bound 0.83645*"). Best lower bound listed:
   `0.83645*` [Kir2026] (disc + Reuleaux 3,5,7-gons, commit c6c6d4e of willk30/optimization-certificates).
2. **PRs** (`gh pr list -R teorth/optimizationproblems --state all --search 13b`): #435 MERGED 2026-11-29 (the Kir2026 row),
   #314 MERGED 2026-11-22, #223 CLOSED 2026-11-03, #136 MERGED (cross-links). Open PRs touching a 13b path: none (40 open PRs scanned by file list).
3. **Tomar**: Zenodo concept 10.5281/zenodo.23509970 resolves to record 24644666 = version "10", published 2026-11-28
   (modified 2026-11-29T06:26), title "A lower bound of 0.8366 for Lebesgue's universal covering problem". GitHub
   tejasvi/lebesgue-cover-bound: tags v9 (10af98606c98, 2026-10-28) and v8; latest commit is still 10af98606c98. Claim: 0.8366, not on the table.
4. **arXiv** (API, abstract search Lebesgue+universal+cover, newest first): latest relevant items are 2608.30538 (Mishra, 0.8344),
   "An exact hierarchy ... certified 0.834 lower bound" (2026-09-01), "A Certified Lower Bound for Lebesgue's Universal Cover Problem" (2026-06-03).
   Nothing at or above 0.8367. GitHub repo search "universal cover Lebesgue" (sorted by update): no other hits.
5. **Best known baseline**: 0.83645 (table, Kir2026); 0.8366 (Tomar, preprint, not on the table). Kir2026's verifiers are
   reproduced on the candidate certificate in REFEREE.md (c).
