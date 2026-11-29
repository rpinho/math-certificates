#!/usr/bin/env python3
"""Clean-room checker: the Levi graph of PG(2,3) violates Written on the Wall conjecture 223.

Conjecture 223 (Fajtlowicz, Written on the Wall, July 2004 compilation, printed page 74, under "Conjectures for
graphs of girth >= 5"): 2-nd smallest eigenvalue of Laplacian <= n / independence.
Laplacian (printed page 52): degree on the diagonal, -1 for adjacent vertices, 0 otherwise, i.e. L = D - A.

This script reads the published certificate (certificate/levi-pg23.edges and certificate/levi-pg23.witness.json)
and checks, with integers and fractions only (no floating point in any decision):
  1. the edge list is a simple graph on 26 vertices with 52 edges, 4-regular;
  2. girth exactly 6, by breadth-first search from every vertex, and again by a direct argument (bipartite,
     no two vertices with two common neighbours, an explicit 6-cycle);
  3. it is the point-line incidence graph of PG(2,3): equal to the graph rebuilt here from the 1-dimensional
     subspaces of F_3^3, and it satisfies the projective-plane axioms;
  4. alpha = 13: an explicit independent set of 13 vertices, and an explicit perfect matching of 13 edges;
  5. the Laplacian characteristic polynomial, computed exactly over the integers by Faddeev-LeVerrier and
     cross-checked against fraction-free (Bareiss) determinants det(tI - L) at 27 integer points, equals
     x (x - 8) (x^2 - 8x + 13)^12;
  6. its second smallest root is 4 - sqrt(3), and 4 - sqrt(3) > 2 = n / alpha because (4 - 2)^2 = 4 > 3;
     independently, Descartes' rule of signs (exact for real-rooted polynomials; L is symmetric) applied to
     p(x + 2) shows exactly one Laplacian eigenvalue is <= 2;
  7. controls: C5, the Petersen graph and the Heawood graph (girth >= 5) satisfy the bound, with alpha by
     exhaustive search and the comparison lambda_2 vs n / alpha decided exactly.
It prints "VERDICT: COUNTEREXAMPLE" only when every check passes, and exits 0; otherwise it exits 1.

Usage: python3 -IB checker.py [--edges FILE] [--witness FILE]
Standard library only, Python 3.8 or later.
"""
import argparse
import itertools
import json
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT = HERE.parent.joinpath('certificate')
FAILS = []
RESULTS = {}


def check(name, ok, detail=''):
    print(f"CHECK {name}: {'PASS' if ok else 'FAIL'}{' - ' + detail if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


# ---------------------------------------------------------------- graphs

def read_edges(path):
    edges = []
    for k, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            raise SystemExit(f'{path}:{k}: expected "u v" with non-negative integers, got {line!r}')
        edges.append((int(parts[0]), int(parts[1])))
    return edges


def adjacency(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def is_simple(n, edges):
    seen = set()
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n) or u == v:
            return False
        e = (min(u, v), max(u, v))
        if e in seen:
            return False
        seen.add(e)
    return True


def girth_bfs(adj):
    """Exact girth: BFS from every root; a non-tree edge (u, w) closes a closed walk of length d(u)+d(w)+1
    containing a cycle, and the shortest cycle is found exactly from any of its vertices."""
    best = None
    for s in range(len(adj)):
        dist, parent = {s: 0}, {s: None}
        dq = deque([s])
        while dq:
            u = dq.popleft()
            for w in adj[u]:
                if w not in dist:
                    dist[w], parent[w] = dist[u] + 1, u
                    dq.append(w)
                elif parent[u] != w:
                    c = dist[u] + dist[w] + 1
                    best = c if best is None else min(best, c)
    return best


def bipartition(adj):
    colour = {}
    for s in range(len(adj)):
        if s in colour:
            continue
        colour[s] = 0
        dq = deque([s])
        while dq:
            u = dq.popleft()
            for w in adj[u]:
                if w not in colour:
                    colour[w] = 1 - colour[u]
                    dq.append(w)
                elif colour[w] == colour[u]:
                    return None
    return colour


def alpha_exhaustive(adj):
    """Maximum independent set size by branching on a vertex of maximum degree (small graphs only)."""
    def mis(vs):
        if not vs:
            return 0
        v = max(vs, key=lambda x: len(adj[x] & vs))
        if not adj[v] & vs:
            return 1 + mis(vs - {v})
        return max(mis(vs - {v}), 1 + mis(vs - {v} - adj[v]))
    return mis(frozenset(range(len(adj))))


# ---------------------------------------------------------------- exact linear algebra and polynomials
# Polynomials are coefficient lists, lowest degree first.

def laplacian(adj):
    n = len(adj)
    return [[len(adj[i]) if i == j else (-1 if j in adj[i] else 0) for j in range(n)] for i in range(n)]


def charpoly_faddeev_leverrier(A):
    """det(xI - A) for an integer matrix, exactly. M_k = A M_{k-1} + c_{n-k+1} I, c_{n-k} = -tr(A M_k) / k;
    the divisions are exact for integer A, and the code asserts it."""
    n = len(A)
    c = [0] * (n + 1)
    c[n] = 1
    M = [[0] * n for _ in range(n)]
    for k in range(1, n + 1):
        AM = [[sum(A[i][t] * M[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        M = [[AM[i][j] + (c[n - k + 1] if i == j else 0) for j in range(n)] for i in range(n)]
        tr = sum(sum(A[i][t] * M[t][i] for t in range(n)) for i in range(n))
        if tr % k:
            raise ArithmeticError('non-integral Faddeev-LeVerrier step')
        c[n - k] = -tr // k
    return c


def det_bareiss(M):
    """Fraction-free Gaussian elimination: exact determinant of an integer matrix."""
    M = [row[:] for row in M]
    n, sign, prev = len(M), 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if M[i][k]), None)
            if swap is None:
                return 0
            M[k], M[swap] = M[swap], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = M[i][j] * M[k][k] - M[i][k] * M[k][j]
                if num % prev:
                    raise ArithmeticError('non-exact Bareiss step')
                M[i][j] = num // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def ppow(a, e):
    out = [1]
    for _ in range(e):
        out = pmul(out, a)
    return out


def peval(p, x):
    acc = 0
    for c in reversed(p):
        acc = acc * x + c
    return acc


def pshift(p, t):
    """Coefficients of p(x + t), exactly (t an int or Fraction), by repeated synthetic division."""
    q = [Fraction(c) for c in p]
    out = []
    while q:
        # divide q by (x - t): remainder q(t) is the next coefficient of p(x + t)
        n = len(q) - 1
        b = [Fraction(0)] * n
        r = q[n]
        for i in range(n - 1, -1, -1):
            b[i] = r
            r = q[i] + r * t
        out.append(r)
        q = b
    return out


def sign_variations(coeffs):
    signs = [1 if c > 0 else -1 for c in coeffs if c != 0]
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


def eigenvalues_at_most(p, t):
    """Number of roots <= t, with multiplicity, of a real-rooted monic polynomial p of degree n. Descartes'
    rule of signs is exact when every root is real: the positive roots of p(x + t), i.e. the roots of p above t,
    number exactly the sign variations of its coefficients."""
    return (len(p) - 1) - sign_variations(pshift(p, t))


def charpoly_checked(L, name):
    """Faddeev-LeVerrier, cross-checked at n+1 integer points against Bareiss determinants of tI - L.
    Two polynomials of degree n agreeing at n+1 points are equal, so the cross-check is a proof."""
    n = len(L)
    p = charpoly_faddeev_leverrier(L)
    agree = all(peval(p, t) == det_bareiss([[(t if i == j else 0) - L[i][j] for j in range(n)] for i in range(n)])
                for t in range(n + 1))
    check(f'{name}: charpoly by Faddeev-LeVerrier equals det(tI - L) by Bareiss at t = 0..{n}', agree)
    check(f'{name}: charpoly monic, x^(n-1) coefficient = -trace(L)', p[n] == 1 and p[n - 1] == -sum(L[i][i] for i in range(n)))
    return p


# ---------------------------------------------------------------- PG(2,3), built here for the label check

def pg2_points(q):
    return [v for v in itertools.product(range(q), repeat=3) if any(v) and next(c for c in v if c) == 1]


def pg2_levi_edges(q):
    pts = pg2_points(q)
    m = len(pts)
    return {(i, m + j) for i, p in enumerate(pts) for j, l in enumerate(pts) if sum(a * b for a, b in zip(p, l)) % q == 0}


# ---------------------------------------------------------------- the instance

def check_instance(edges_path, witness_path):
    edges = read_edges(edges_path)
    W = json.loads(Path(witness_path).read_text())
    n = 1 + max(max(e) for e in edges)
    adj = adjacency(n, edges)
    print(f'# certificate {Path(edges_path).name}: {len(edges)} edge lines, {n} vertices')

    check('simple graph (no loops, no repeated edges, labels 0..n-1)', is_simple(n, edges))
    check('n = 26', n == 26, f'n = {n}')
    check('52 edges', len(edges) == 52, f'm = {len(edges)}')
    check('4-regular', all(len(a) == 4 for a in adj), f'degrees {sorted({len(a) for a in adj})}')

    g = girth_bfs(adj)
    check('girth = 6 by BFS from every vertex', g == 6, f'girth = {g}')
    colour = bipartition(adj)
    two_common = [(u, v) for u, v in itertools.combinations(range(n), 2) if len(adj[u] & adj[v]) >= 2]
    cyc = W['cycle6']
    cyc_ok = (len(cyc) == 6 and len(set(cyc)) == 6 and all(0 <= v < n for v in cyc)
              and all(cyc[(i + 1) % 6] in adj[cyc[i]] for i in range(6)))
    check('girth = 6 directly: bipartite (no odd cycle), no pair with 2 common neighbours (no 4-cycle), explicit 6-cycle',
          colour is not None and not two_common and cyc_ok, f'6-cycle {cyc}')

    # label: this is the Levi graph of PG(2,3)
    E = {(min(u, v), max(u, v)) for u, v in edges}
    check('certificate equals the incidence graph rebuilt from 1-dim subspaces of F_3^3 (same labelling)',
          E == pg2_levi_edges(3))
    P, Lns = range(13), range(13, 26)
    axioms = (all(not (adj[u] & set(P)) for u in P) and all(not (adj[l] & set(Lns)) for l in Lns)
              and all(len(adj[a] & adj[b]) == 1 for a, b in itertools.combinations(P, 2))
              and all(len(adj[a] & adj[b]) == 1 for a, b in itertools.combinations(Lns, 2))
              and any(all(len(adj[a] & adj[b] & adj[c]) == 0 for a, b, c in itertools.combinations(F, 3))
                      for F in itertools.combinations(P, 4)))
    check('projective-plane axioms: two points share exactly one line, two lines share exactly one point, '
          'a quadrangle exists, 4 points per line (order 3)', axioms)

    # alpha = 13
    I = W['independent_set']
    i_ok = (len(set(I)) == 13 and all(0 <= v < n for v in I)
            and all(b not in adj[a] for a, b in itertools.combinations(I, 2)))
    check('alpha >= 13: explicit independent set of 13 vertices, all 78 pairs non-adjacent', i_ok, f'{sorted(I)}')
    Mt = [tuple(e) for e in W['perfect_matching']]
    covered = [v for e in Mt for v in e]
    m_ok = (len(Mt) == 13 and all(len(e) == 2 and e[1] in adj[e[0]] for e in Mt)
            and len(covered) == 26 and set(covered) == set(range(n)))
    check('alpha <= 13: explicit perfect matching, 13 edges each in the graph, pairwise disjoint, covering all 26 '
          'vertices (an independent set holds at most one end of each)', m_ok)
    alpha = 13 if (i_ok and m_ok) else None
    bound = Fraction(n, alpha) if alpha else None
    check('n / alpha = 2', bound == 2, f'n/alpha = {bound}')

    # Laplacian spectrum
    L = laplacian(adj)
    check('Laplacian L = D - A: degree on diagonal, -1 for adjacent, 0 otherwise; rows sum to 0',
          all(sum(r) == 0 for r in L) and all(L[i][j] == L[j][i] for i in range(n) for j in range(n)))
    p = charpoly_checked(L, 'Levi PG(2,3)')
    target = pmul(pmul([0, 1], [-8, 1]), ppow([13, -8, 1], 12))
    check('det(xI - L) = x (x - 8) (x^2 - 8x + 13)^12, coefficient by coefficient', p == target)

    # roots of x^2 - 8x + 13 are 4 -/+ sqrt(3) (discriminant 64 - 52 = 12 = 4*3)
    check('x^2 - 8x + 13 has roots 4 -/+ sqrt(3): discriminant 8^2 - 4*13 = 12 = 2^2 * 3', 8 * 8 - 4 * 13 == 12)
    # ordering 0 < 4 - sqrt3 < 4 + sqrt3 < 8: sqrt3 < 4 because 3 < 16; sqrt3 > 0
    check('root order 0 < 4 - sqrt3 < 4 + sqrt3 < 8 (sqrt3 < 4 since 3 < 4^2)', 3 < 4 ** 2)
    check('multiplicities 1 + 12 + 12 + 1 = 26 = n, so the 2nd smallest eigenvalue is 4 - sqrt3 '
          '(counting with multiplicity or counting distinct values)', 1 + 12 + 12 + 1 == n)
    check('4 - sqrt3 > 2 = n/alpha  <=>  2 > sqrt3  <=>  (4 - 2)^2 = 4 > 3', (4 - 2) ** 2 > 3 and bound == 2)
    k = eigenvalues_at_most(p, bound) if bound else None
    check('independent route: Descartes on p(x + n/alpha) gives exactly 1 eigenvalue <= n/alpha (the 0), '
          'so lambda_2 > n/alpha', k == 1, f'#eigenvalues <= {bound}: {k}')
    RESULTS.update(n=n, m=len(edges), regular_degree=4, girth=g, alpha=alpha, n_over_alpha=str(bound),
                   laplacian_charpoly='x*(x-8)*(x^2-8*x+13)^12' if p == target else None,
                   lambda2='4-sqrt(3)', lambda2_decimal='2.26795 (display only)',
                   eigenvalues_le_n_over_alpha=k, is_levi_pg23=E == pg2_levi_edges(3))


# ---------------------------------------------------------------- controls

def petersen():
    e = [(i, (i + 1) % 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
    return 10, e


def heawood():
    # LCF [5,-5]^7: a 14-cycle plus chords i -- i+5 for even i
    e = [(i, (i + 1) % 14) for i in range(14)] + [(i, (i + 5) % 14) for i in range(0, 14, 2)]
    return 14, e


def c5():
    return 5, [(i, (i + 1) % 5) for i in range(5)]


CONTROLS = {
    # name: (graph, expected alpha, expected girth, expected Laplacian charpoly, exact lambda_2 in words)
    'C5': (c5, 2, 5, pmul([0, 1], ppow([5, -5, 1], 2)), '(5 - sqrt5)/2'),
    'Petersen': (petersen, 4, 5, pmul(pmul([0, 1], ppow([-2, 1], 5)), ppow([-5, 1], 4)), '2'),
    'Heawood': (heawood, 7, 6, pmul(pmul([0, 1], [-6, 1]), ppow([7, -6, 1], 6)), '3 - sqrt2'),
}


def check_controls():
    out = {}
    for name, (build, a_exp, g_exp, poly_exp, lam2) in CONTROLS.items():
        n, edges = build()
        adj = adjacency(n, edges)
        a, g = alpha_exhaustive(adj), girth_bfs(adj)
        check(f'control {name}: simple, girth {g_exp} (>= 5), alpha {a_exp} by exhaustive search',
              is_simple(n, edges) and g == g_exp and a == a_exp, f'n={n} girth={g} alpha={a}')
        p = charpoly_checked(laplacian(adj), f'control {name}')
        check(f'control {name}: Laplacian charpoly as expected (lambda_2 = {lam2})', p == poly_exp)
        t = Fraction(n, a)
        k = eigenvalues_at_most(p, t)
        check(f'control {name}: lambda_2 <= n/alpha = {t} (>= 2 eigenvalues <= n/alpha, exact Descartes count), '
              f'so the conjecture holds here', k >= 2, f'#eigenvalues <= {t}: {k}')
        out[name] = dict(n=n, girth=g, alpha=a, n_over_alpha=str(t), lambda2=lam2, eigenvalues_le_n_over_alpha=k,
                         satisfies_223=k >= 2)
    RESULTS['controls'] = out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--edges', default=str(CERT.joinpath('levi-pg23.edges')))
    ap.add_argument('--witness', default=str(CERT.joinpath('levi-pg23.witness.json')))
    a = ap.parse_args()
    check_instance(a.edges, a.witness)
    check_controls()
    RESULTS['checks_failed'] = FAILS
    print('RESULTS ' + json.dumps(RESULTS, sort_keys=True))
    if FAILS:
        print(f'VERDICT: NOT ESTABLISHED ({len(FAILS)} check(s) failed)')
        return 1
    print('VERDICT: COUNTEREXAMPLE')
    return 0


if __name__ == '__main__':
    sys.exit(main())
