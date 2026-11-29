"""Referee's own witness check: planarity (own face tracing of the given rotation + Euler,
and networkx LR test), C4-freeness (no pair with 2 common neighbours), exact alpha (own B&B)."""
import json, sys, itertools
import networkx as nx

def alpha(adj, S):
    if not S: return 0
    bv = min(S, key=lambda u: len(adj[u] & S))
    if len(adj[bv] & S) <= 1:
        return 1 + alpha(adj, S - adj[bv] - {bv})
    return max(1 + alpha(adj, S - adj[u] - {u}) for u in (adj[bv] & S) | {bv})

def faces_from_rotation(rot):
    # dart (u,v): next dart is (v, w) with w = successor of u in rotation at v
    darts = {(u, v) for u in range(len(rot)) for v in rot[u]}
    seen, faces = set(), 0
    for d in darts:
        if d in seen: continue
        faces += 1
        cur = d
        while cur not in seen:
            seen.add(cur)
            u, v = cur
            r = rot[v]; i = r.index(u)
            cur = (v, r[(i + 1) % len(r)])
    return faces

def check(path):
    J = json.load(open(path))
    E = [tuple(e) for e in J["edges"]]
    n = len(J["rotation"])
    adj = [set() for _ in range(n)]
    for u, v in E:
        assert u != v and v not in adj[u], "loop/multi-edge"
        adj[u].add(v); adj[v].add(u)
    assert all(set(J["rotation"][u]) == adj[u] and len(J["rotation"][u]) == len(adj[u]) for u in range(n)), "rotation != adjacency"
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
    comps = nx.number_connected_components(G)
    iso = sum(1 for u in range(n) if not adj[u])
    F = faces_from_rotation(J["rotation"])
    # Euler for a rotation system: sum over components of (V_c - E_c + F_c) = 2 per component (isolated vertex: 1 face counted separately)
    euler_ok = (n - iso) - len(E) + F == 2 * (comps - iso)
    lr = nx.check_planarity(G)[0]
    c4 = [(i, j) for i, j in itertools.combinations(range(n), 2) if len(adj[i] & adj[j]) >= 2]
    a = alpha(adj, frozenset(range(n)))
    I = J.get("independent_set", [])
    I_ok = all(v not in adj[u] for u, v in itertools.combinations(I, 2))
    print(f"{path}: n={n} m={len(E)} components={comps} faces={F} euler_genus0={euler_ok} LR_planar={lr} "
          f"C4_pairs={len(c4)} alpha={a} witness_set_size={len(I)} witness_independent={I_ok} 16a>=5n:{16*a>=5*n}")

for p in sys.argv[1:]: check(p)
