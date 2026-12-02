"""Brute-force anchored K_t polynomial for small Cayley step graphons (test oracle for k7count).

Enumerates every tuple (x_1 = 0, x_2, ..., x_t) in G^(t-1) directly (repeats included),
computes the type of each of the C(t,2) position pairs, and histograms the exponent vectors.
Usage: brute.py typefile t  -> JSON like k7count.
"""
import sys, json, itertools
import numpy as np


def main():
    fn, t = sys.argv[1], int(sys.argv[2])
    tok = open(fn).read().split()
    n, L = int(tok[0]), int(tok[1])
    typ = np.array([int(x) for x in tok[2:2 + n]], dtype=np.int64)
    hist = {}
    rest = t - 2  # coordinates x_3..x_t enumerated in a vectorised block for each x_2
    grids = np.indices((n,) * rest).reshape(rest, -1) if rest > 0 else np.zeros((0, 1), dtype=np.int64)
    for x2 in range(n):
        cols = [np.zeros(grids.shape[1], dtype=np.int64), np.full(grids.shape[1], x2, dtype=np.int64)]
        cols += [grids[i] for i in range(rest)]
        ok = np.ones(grids.shape[1], dtype=bool)
        e = np.zeros((L + 1, grids.shape[1]), dtype=np.int64)
        for i, j in itertools.combinations(range(t), 2):
            ty = typ[cols[i] ^ cols[j]]
            ok &= ty >= 0
            for l in range(1, L + 1):
                e[l] += ty == l
        e1 = e[1][ok] if L >= 1 else np.zeros(ok.sum(), dtype=np.int64)
        e2 = e[2][ok] if L >= 2 else np.zeros(ok.sum(), dtype=np.int64)
        key = e1 + 22 * e2
        bc = np.bincount(key, minlength=22 * 22)
        for k in np.nonzero(bc)[0]:
            hist[int(k)] = hist.get(int(k), 0) + int(bc[k])
    out = [[k % 22, k // 22, str(v)] for k, v in sorted(hist.items())]
    print(json.dumps({"n": n, "L": L, "t": t, "coeffs": out}))


if __name__ == "__main__":
    main()
