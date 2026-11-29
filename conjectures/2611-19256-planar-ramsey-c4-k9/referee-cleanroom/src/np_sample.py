#!/usr/bin/env python3 -I
"""np_sample.py S OUT  (reservoir_file total_count)...
Each worker kept a uniform reservoir (Algorithm R) of its own nonplanar rejects.
Draw an exactly uniform sample of size S from the union of all workers' rejects:
choose S distinct global indices uniformly, count how many fall in each worker's
range (multivariate hypergeometric), then take that many uniformly from the
worker's reservoir (a uniform subsample of a uniform sample is uniform)."""
import sys, random
S = int(sys.argv[1]); out = sys.argv[2]; args = sys.argv[3:]
pairs = [(args[i], int(args[i + 1])) for i in range(0, len(args), 2)]
N = sum(c for _, c in pairs)
random.seed(1129)
S = min(S, N)
idx = random.sample(range(N), S)
bounds = []; acc = 0
for f, c in pairs: bounds.append((acc, acc + c)); acc += c
need = [sum(1 for x in idx if lo <= x < hi) for lo, hi in bounds]
res = []
for (f, c), s in zip(pairs, need):
    lines = [l for l in open(f) if l.strip()]
    assert len(lines) == min(c, len(lines)) and s <= len(lines), (f, c, s, len(lines))
    res += random.sample(lines, s)
open(out, "w").writelines(res)
print({"total_rejects": N, "sample": len(res), "per_worker": need})
