You asked: decide as a clean-room referee whether PR(C4,K9)=26 (every planar graph on 26 vertices has a C4 subgraph or an independent 9-set; some planar C4-free 25-vertex graph has alpha=8), with my own checker and enumeration, REPORT.md, REPLAY.json. I will: write my own witness checker and my own exhaustive order-26 search (vertex-extension of C4-free planar graphs with alpha caps, nauty only for canonical labelling/planarity), run the stated controls, cross-check planarity with a non-nauty implementation, and report.

# STATUS
- 07:10 built nauty 2.9.3 / plantri 5.8 from vendor tarballs; plantri -u 10 = 233; geng -c 8 | planarg = 5974.
- direct (geng -f + my PRUNE: alpha<=k, nauty planarity, Dowden) gives P(R,t-1)=0, P(R-1,t-1)>0 for R=4,7,10,13,17.
- glue (min-degree gluing, src/glue.c) reproduces every direct catalog k=2..5, n=1..17 byte-identically.
- next: glue k=6 n=18,19,20; control k=6 n=16 vs direct; then k=7 n=22,23; then k=8 n=26.
- 07:10 glue k=6: P(18,6)=247732, P(19,6)=147, P(20,6)=0 (R_7=20 reproduced). Checker (src/checker.py, stdlib) written: DMP planarity agrees per-graph with planarg on all 274,668 9-vertex graphs and gives 5974 on geng -c 8. Witnesses: kelly, lower-25 (alpha 8), lower-28 (alpha 9) valid; corrupted rejected (claimed IS size 4, alpha 5).
- disk 97% full (30 GB free): NP rejects now reservoir-sampled except at order 23 (all kept).
- 07:08 launched glue P(22,7) (3 workers).
- 07:58 P(22,7)=15459 (3046 s wall, 3 workers; ~761M leaves, almost all nonplanar). P(23,7)=0 (R_8=23 reproduced), 7195 labelled nonplanar rejects kept (cat/NP_23_7.g6).
- note: edited src/pipeline.sh while the 22 run was executing; bash hit a syntax error after the run had already written+recorded P_22_7 (verified sorted-unique and labelg-stable). No effect on results.
- 07:59 launched glue P(26,8) (d=3 from P(22,7); reservoir 100k nonplanar rejects per worker).
- 08:01 P(26,8)=0: 15459 H x d=3 -> 16,268,390 leaves, all nonplanar (nauty). DMP: order-23 all 7195 nonplanar; order-26 uniform 150k sample all nonplanar; accepted P(22,7) all planar.
- 08:12 control P(16,6) glue == direct (4,959,531, byte-identical). Dowden sanity n<=12 ok.
- 08:15 running DMP on all 16,268,390 order-26 rejects (3 workers), REPORT.md drafted.
- spec conflict noted: rules want "Shipped:" as REPORT line 1, job spec wants "RESULT:" line 1; used RESULT line 1, Shipped line 2.
- 08:30 DMP on ALL 16,268,390 order-26 nonplanar rejects: 16,268,390 nonplanar, 0 planar (1079 s incl. 139 s glue rerun).
- 08:33 REPORT.md, REPLAY.json, CATALOGS.tsv written. Compressed regenerable reject files (tmp/np26/np_*.gz, cat/NP_18_6.g6.gz). No workers left running.
- DONE: VERDICT HOLDS. Suggestion (not done, rule 7): Kuratowski certificates for the order-26 rejects would remove trust in both planarity codes.
