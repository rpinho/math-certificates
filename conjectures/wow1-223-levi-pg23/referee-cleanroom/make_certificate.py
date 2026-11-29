#!/usr/bin/env python3
"""Write the certificate for the Levi graph of PG(2,3): the edge list and the witnesses for alpha = 13.

Points of PG(2,3) are the 1-dimensional subspaces of F_3^3, lines are the 2-dimensional ones. A 2-dimensional
subspace is the kernel of a nonzero linear form, so lines are also indexed by 1-dimensional subspaces (of the dual),
and point p lies on line l iff p . l = 0 (mod 3). Vertices 0-12 are points, 13-25 are lines.

Outputs (paths relative to the packet root):
  certificate/levi-pg23.edges          one "u v" pair per line, 0-based, u a point, v a line
  certificate/levi-pg23.witness.json   an independent set of size 13, a perfect matching and a 6-cycle

Standard library only. The checker (checker.py) re-derives nothing from this script: it reads the files and
checks every claim in them exactly.
"""
import itertools
import json
from pathlib import Path

Q = 3
ROOT = Path(__file__).resolve().parent.parent


def projective_points(q=Q):
    """Normalised representatives of the 1-dim subspaces of F_q^3: first nonzero coordinate equal to 1."""
    pts = []
    for v in itertools.product(range(q), repeat=3):
        nz = [c for c in v if c]
        if nz and nz[0] == 1:
            pts.append(v)
    return pts


def levi_edges(q=Q):
    pts = projective_points(q)
    m = len(pts)
    return [(i, m + j) for i, p in enumerate(pts) for j, l in enumerate(pts)
            if sum(a * b for a, b in zip(p, l)) % q == 0]


def perfect_matching(n, edges):
    """Kuhn's augmenting paths on the bipartite graph points -> lines."""
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    match_line = {}

    def augment(u, seen):
        for v in adj[u]:
            if v in seen:
                continue
            seen.add(v)
            if v not in match_line or augment(match_line[v], seen):
                match_line[v] = u
                return True
        return False

    for u in range(n):
        if not augment(u, set()):
            raise SystemExit('no perfect matching found')
    return sorted((u, v) for v, u in match_line.items())


def six_cycle(edges):
    """Points p0, p1, p2 not on a common line, and the three lines joining them in pairs."""
    E = set(edges)
    on = lambda p, l: (p, l) in E
    pts = sorted({u for u, _ in edges})
    lines = sorted({v for _, v in edges})
    for p0, p1, p2 in itertools.combinations(pts, 3):
        if any(on(p0, l) and on(p1, l) and on(p2, l) for l in lines):
            continue
        l01 = next(l for l in lines if on(p0, l) and on(p1, l))
        l12 = next(l for l in lines if on(p1, l) and on(p2, l))
        l20 = next(l for l in lines if on(p2, l) and on(p0, l))
        return [p0, l01, p1, l12, p2, l20]
    raise SystemExit('no triangle of points found')


def main():
    pts = projective_points()
    edges = levi_edges()
    (ROOT / 'certificate').mkdir(exist_ok=True)
    (ROOT / 'certificate' / 'levi-pg23.edges').write_text(''.join(f'{u} {v}\n' for u, v in edges))
    witness = {
        'graph': 'point-line incidence graph (Levi graph) of PG(2,3); vertices 0-12 points, 13-25 lines',
        'points': {str(i): list(p) for i, p in enumerate(pts)},
        'lines_as_dual_vectors': {str(13 + j): list(p) for j, p in enumerate(pts)},
        'independent_set': list(range(len(pts))),
        'perfect_matching': [list(e) for e in perfect_matching(len(pts), edges)],
        'cycle6': six_cycle(edges),
    }
    (ROOT / 'certificate' / 'levi-pg23.witness.json').write_text(json.dumps(witness, indent=1) + '\n')
    print(f'wrote {len(edges)} edges and witnesses')


if __name__ == '__main__':
    main()
