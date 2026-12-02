# Referee evidence

The producer was Claude Sonnet 5.5. A clean-room AI referee on a different model family, OpenAI gpt-6.2-astra, wrote its own rational checker from the proof and certificate.

Its verdict was **HOLDS WITH CAVEATS**. Its front end checks signs, normals, strip inequalities, root coverage and tree structure. Its C/GMP kernel recomputes the leaf bounds. The rigorous traversal by referee/geometry.c covered all 2633672 leaves and returned a maximum with decimal prefix 1.7269999971851. [Report and exact fraction](REFEREE.md) · [Checker](check.py) · [Kernel](geometry.c)

During the original review Kirschenman's C/GMP verifier accepted the complete tree. His Python/flint CLI checked the structure and gave an attributable checkpoint for 850000 leaves. A disjoint range replay added 475000. The documented Python coverage was 1325000 distinct leaves. [Original CLI output](logs/kir-python.log) · [Disjoint range](logs/flint-tail.log)

### Release replay

On the release copy Kirschenman's unmodified Python/flint CLI ran to ACCEPT on every leaf. His C/GMP CLI and the referee checker also completed the full tree. This closes the original Python-coverage caveat. [Python output](../release_validation/python-flint.log) · [GMP output](../release_validation/c-gmp.log) · [Referee output](../release_validation/referee.log) [Run instructions](../REPRODUCE.md)

### Archival edits

Local home paths in two Python warning lines have been made relative to the Python installation. The certificate path now resolves from this directory. The referee is described as a clean-room AI referee. Its checker log is archived at [the full traversal](logs/referee-check.log). Editorial changes to source comments and headings do not alter any computation. The dated verdict, its partial runs and all three perturbations are retained. The original Tao table wording is attributed in the report. Background sources use pinned links, including the Git blob for the Atlas Lean source. [Controls](logs/controls.log) · [Baseline](logs/baseline.log)
