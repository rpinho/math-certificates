# Checking a witness

Run `python3 certificates/check.py --expect equal certificates/kelly-figure1.json` from the job directory. Omit `--expect` to accept any correctly certified independence number. Use `--expect below` when checking a proposed counterexample.

A witness contains a zero-based edge list, the cyclic order of neighbors of every vertex and one maximum independent set. The checker reconstructs each graph property from these fields. `corrupted-figure1.json` deliberately shortens the independent set and should exit with status 1. Logs identify which files are controls, extremal examples and witnesses for other search families.

The order-26 core catalog is stored as [gzip-compressed graph6](cores-22-a7.g6.gz). `cores-25-a8-degree2.g6.gz` is the independently rebuilt catalog for the completed order-29 subcase. `order29-degree2-candidates.g6.gz` contains the 15,836 graph6 rows passed to the final planarity checks. Both planarity implementations accepted zero. The [producer search notes](../code/SEARCH.md) give the regeneration commands in their original working layout. The [packet replay instructions](../README.md#replay) give the packaged paths.

`sampled-25-a8-degree3.g6.gz` contains the 50,474 order-25 cores from the exploratory search of the remaining branch. The final search across these sampled cores produced zero candidates.
