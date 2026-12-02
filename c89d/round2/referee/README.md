# Referee record

A clean-room AI referee on a different model family (Claude Opus 5.5, producer gpt-6.2-astra) read the producer’s report and certificate. It wrote the exact C counter, table builder, rational evaluator and small-table brute-force oracle. Its count returned the claimed fraction exactly. Exponent histograms agreed on 54 of 54 oracle cases. [Verdict and methods](REFEREE.md) · [Candidate output](out/cand_value.json)

During the original run two control threads overlapped the six-thread candidate count for about 4.5 minutes, exceeding the referee’s six-core cap by two threads. The two DFL colour conventions and the perturbation results are retained in the original outputs. The producer’s strict-local-minimum claim was not checked and is unnecessary for the upper bound.

The archive contains the referee source, generated test inputs, timing logs and numerical outputs. The home-relative Python executable in the report’s command block has been replaced by `python3`. Paths in the original account refer to its run layout. The [release replay](../REPRODUCE.md) reconstructs that layout in scratch space. The [producer excerpt](sources/producer-excerpt.md) preserves the exact bound and construction sections of the longer report the referee read. The replay manifest identifies the original full report and excerpt separately.
