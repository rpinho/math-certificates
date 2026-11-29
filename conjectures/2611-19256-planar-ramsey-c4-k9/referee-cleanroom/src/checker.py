#!/usr/bin/env python3 -I
"""checker.py -- clean-room checker (stdlib only), written for math_c4clean_1129.

  checker.py witness FILE.json      verify a lower-bound witness from the definitions
  checker.py dmp  FILE.g6 [N]       independent planarity (DMP) on graph6 lines
                                     (all lines, or a uniform random sample of N)
  checker.py dmpcount               read graph6 on stdin, print planar / nonplanar counts

Planarity here never uses nauty: (1) the rotation system is face-traced and
checked against Euler's formula per component; (2) an independent
Demoucron-Malgrange-Pertuiset (1964) path-embedding test written below.
C4 (as a subgraph) is found by brute force over 4-tuples.  alpha is computed
by two different exact methods (degree-branching and Bron-Kerbosch on the
complement)."""
import json, sys, random, itertools
sys.setrecursionlimit(10000)

# ---------------- graph6 ----------------
def g6_decode(s):
    s = s.strip()
    n = ord(s[0]) - 63
    bits = []
    for ch in s[1:]:
        x = ord(ch) - 63
        for b in range(5, -1, -1):
            bits.append((x >> b) & 1)
    adj = [set() for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i].add(j); adj[j].add(i)
            k += 1
    return n, adj

# ---------------- DMP planarity ----------------
def _blocks(n, adj):
    """biconnected components as lists of edges (Hopcroft-Tarjan)."""
    disc = [-1] * n; low = [0] * n; t = [0]; stack = []; out = []
    def dfs(u, parent):
        disc[u] = low[u] = t[0]; t[0] += 1
        for w in adj[u]:
            if disc[w] == -1:
                stack.append((u, w)); dfs(w, u)
                low[u] = min(low[u], low[w])
                if low[w] >= disc[u]:
                    comp = []
                    while True:
                        e = stack.pop(); comp.append(e)
                        if e == (u, w): break
                    out.append(comp)
            elif w != parent and disc[w] < disc[u]:
                stack.append((u, w)); low[u] = min(low[u], disc[w])
    for v in range(n):
        if disc[v] == -1: dfs(v, -1)
    return out

def _dmp_block(edges):
    V = set(); A = {}
    for u, w in edges:
        V.add(u); V.add(w)
        A.setdefault(u, set()).add(w); A.setdefault(w, set()).add(u)
    nv, ne = len(V), len(edges)
    if nv <= 4: return True
    if ne > 3 * nv - 6: return False
    # find a cycle by DFS
    start = next(iter(V)); parent = {start: None}; order = [start]; st = [start]; cyc = None
    depth = {start: 0}
    seen = {start}
    def find_cycle():
        stack = [(start, iter(A[start]))]
        while stack:
            u, it = stack[-1]
            for w in it:
                if w not in seen:
                    seen.add(w); parent[w] = u; depth[w] = depth[u] + 1
                    stack.append((w, iter(A[w]))); break
                elif w != parent[u] and depth[w] < depth[u]:
                    c = [u]; x = u
                    while x != w: x = parent[x]; c.append(x)
                    return c
            else:
                stack.pop()
        return None
    cyc = find_cycle()
    if cyc is None: return True
    HV = set(cyc)
    HE = set()
    for i in range(len(cyc)):
        a, b = cyc[i], cyc[(i + 1) % len(cyc)]
        HE.add(frozenset((a, b)))
    faces = [list(cyc), list(cyc)]
    while True:
        frags = []   # (attachments set, path-finder data)
        for u in HV:
            for w in A[u]:
                if w in HV and u < w and frozenset((u, w)) not in HE:
                    frags.append(({u, w}, ('e', u, w)))
        rest = V - HV; done = set()
        for s in rest:
            if s in done: continue
            comp = {s}; q = [s]; done.add(s)
            while q:
                x = q.pop()
                for y in A[x]:
                    if y not in HV and y not in done:
                        done.add(y); comp.add(y); q.append(y)
            att = set()
            for x in comp:
                for y in A[x]:
                    if y in HV: att.add(y)
            frags.append((att, ('c', comp)))
        if not frags: return True
        chosen = None
        for att, data in frags:
            adm = [i for i, f in enumerate(faces) if att <= set(f)]
            if not adm: return False
            if chosen is None or (len(adm) == 1 and len(chosen[2]) > 1):
                chosen = (att, data, adm)
        att, data, adm = chosen
        fi = adm[0]
        if data[0] == 'e':
            path = [data[1], data[2]]
        else:
            comp = data[1]
            a1 = sorted(att)[0]
            # BFS inside comp from neighbours of a1 to a vertex adjacent to another attachment
            prev = {}; q = []
            for x in sorted(A[a1]):
                if x in comp and x not in prev: prev[x] = None; q.append(x)
            path = None; qi = 0
            while qi < len(q) and path is None:
                x = q[qi]; qi += 1
                for y in sorted(A[x]):
                    if y in HV and y != a1:
                        p = [y, x]; z = x
                        while prev[z] is not None: z = prev[z]; p.append(z)
                        p.append(a1); path = p[::-1]; break
                    if y in comp and y not in prev:
                        prev[y] = x; q.append(y)
            if path is None:
                raise RuntimeError("block not biconnected?")
        u, v = path[0], path[-1]; interior = path[1:-1]
        f = faces[fi]; L = len(f); i = f.index(u); j = f.index(v)
        arc1 = [f[(i + t) % L] for t in range(((j - i) % L) + 1)]   # u .. v
        arc2 = [f[(j + t) % L] for t in range(((i - j) % L) + 1)]   # v .. u
        fa = arc1 + interior[::-1]
        fb = arc2 + interior
        faces[fi] = fa; faces.append(fb)
        for x in interior: HV.add(x)
        for a, b in zip(path, path[1:]): HE.add(frozenset((a, b)))

def dmp_planar(n, adj):
    ne = sum(len(a) for a in adj) // 2
    if n >= 3 and ne > 3 * n - 6: return False
    for comp in _blocks(n, adj):
        if len(comp) >= 9 and not _dmp_block(comp):   # K5 / K3,3 subdivisions need >= 9 edges
            return False
    return True

# ---------------- rotation system / Euler ----------------
def euler_check(n, adj, rot):
    for v in range(n):
        if len(rot[v]) != len(set(rot[v])) or set(rot[v]) != adj[v]:
            return False, "rotation of %d does not match its neighbourhood" % v
    pos = [{w: i for i, w in enumerate(rot[v])} for v in range(n)]
    darts = {(u, w) for u in range(n) for w in adj[u]}
    faces = 0; seen = set()
    for d0 in sorted(darts):
        if d0 in seen: continue
        faces += 1; d = d0
        while d not in seen:
            seen.add(d); u, v = d
            r = rot[v]; w = r[(pos[v][u] + 1) % len(r)]
            d = (v, w)
    # components
    comp = 0; mark = [False] * n
    for s in range(n):
        if mark[s]: continue
        comp += 1; st = [s]; mark[s] = True
        while st:
            x = st.pop()
            for y in adj[x]:
                if not mark[y]: mark[y] = True; st.append(y)
    iso = sum(1 for v in range(n) if not adj[v])
    F = faces + iso                     # an isolated vertex bounds one face of its own sphere
    E = sum(len(a) for a in adj) // 2
    ok = (n - E + F == 2 * comp)
    return ok, "V=%d E=%d faces=%d components=%d  V-E+F=%d vs 2C=%d" % (n, E, F, comp, n - E + F, 2 * comp)

# ---------------- C4 brute force ----------------
def c4_brute(n, adj):
    for a, b, c, d in itertools.permutations(range(n), 4):
        if a < b and a < c and a < d and b < d:          # canonical rotation/reflection
            if b in adj[a] and c in adj[b] and d in adj[c] and a in adj[d]:
                return (a, b, c, d)
    return None

# ---------------- alpha, two methods ----------------
def alpha_branch(n, adj):
    N = [sum(1 << w for w in adj[v]) for v in range(n)]
    def rec(P):
        if P == 0: return 0
        best = -1; bd = -1; x = P
        while x:
            v = (x & -x).bit_length() - 1; x &= x - 1
            dg = bin(N[v] & P).count('1')
            if dg <= 1: return 1 + rec(P & ~(N[v] | (1 << v)))
            if dg > bd: bd = dg; best = v
        return max(rec(P & ~(1 << best)), 1 + rec(P & ~(N[best] | (1 << best))))
    return rec((1 << n) - 1)

def alpha_bk(n, adj):
    """max clique of the complement by Bron-Kerbosch with pivoting."""
    comp = [set(range(n)) - adj[v] - {v} for v in range(n)]
    best = [0]
    def bk(R, P, X):
        if not P and not X:
            best[0] = max(best[0], len(R)); return
        if len(R) + len(P) <= best[0]: return
        u = max(P | X, key=lambda z: len(comp[z] & P))
        for v in list(P - comp[u]):
            bk(R | {v}, P & comp[v], X & comp[v]); P = P - {v}; X = X | {v}
    bk(set(), set(range(n)), set())
    return best[0]

# ---------------- witness ----------------
def check_witness(path):
    W = json.load(open(path))
    E = [tuple(e) for e in W["edges"]]; rot = W["rotation"]; I = W["independent_set"]
    n = max(len(rot), 1 + max(max(e) for e in E))
    res = {"file": path, "n": n, "m": len(E)}
    problems = []
    adj = [set() for _ in range(n)]
    for u, w in E:
        if u == w: problems.append("loop %d" % u)
        if w in adj[u]: problems.append("duplicate edge %d-%d" % (u, w))
        adj[u].add(w); adj[w].add(u)
    if len(rot) != n: problems.append("rotation length %d != n %d" % (len(rot), n))
    ok, msg = euler_check(n, adj, rot) if len(rot) == n else (False, "no rotation")
    res["euler_planar"] = ok; res["euler"] = msg
    if not ok: problems.append("rotation system is not a planar embedding: " + msg)
    res["dmp_planar"] = dmp_planar(n, adj)
    if not res["dmp_planar"]: problems.append("DMP: nonplanar")
    c4 = c4_brute(n, adj); res["c4"] = c4
    if c4: problems.append("contains C4 %s" % (c4,))
    a1, a2 = alpha_branch(n, adj), alpha_bk(n, adj)
    res["alpha_branch"] = a1; res["alpha_bk"] = a2
    if a1 != a2: problems.append("alpha methods disagree")
    indep = len(set(I)) == len(I) and all(0 <= x < n for x in I) and \
        all(b not in adj[a] for a, b in itertools.combinations(I, 2))
    res["claimed_independent_set_size"] = len(I); res["claimed_set_is_independent"] = indep
    if not indep: problems.append("claimed independent set is not independent")
    if len(I) != a1: problems.append("claimed set size %d != alpha %d" % (len(I), a1))
    res["problems"] = problems
    res["valid"] = not problems
    if not problems:
        res["certifies"] = "PR(C4,K%d) >= %d" % (a1 + 1, n + 1)
    return res

def main():
    if sys.argv[1] == "witness":
        out = [check_witness(p) for p in sys.argv[2:]]
        print(json.dumps(out, indent=1))
        sys.exit(0 if all(r["valid"] for r in out) else 1)
    if sys.argv[1] == "dmp":
        lines = [l for l in open(sys.argv[2]) if l.strip()]
        if len(sys.argv) > 3 and int(sys.argv[3]) < len(lines):
            random.seed(20261129); lines = random.sample(lines, int(sys.argv[3]))
        p = q = 0
        for l in lines:
            n, adj = g6_decode(l)
            if dmp_planar(n, adj): p += 1
            else: q += 1
        print(json.dumps({"file": sys.argv[2], "tested": len(lines), "dmp_planar": p, "dmp_nonplanar": q}))
        return
    if sys.argv[1] == "dmpcount":
        p = q = 0
        for l in sys.stdin:
            if not l.strip() or l[0] == '>': continue
            n, adj = g6_decode(l)
            if dmp_planar(n, adj): p += 1
            else: q += 1
        print(p, q)

if __name__ == "__main__":
    main()
