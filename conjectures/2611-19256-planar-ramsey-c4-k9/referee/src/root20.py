"""n=30 4-regular case: G is the line graph of a connected planar cubic root R of girth>=5 on 20 vertices,
alpha(G) = matching number of R. Count roots with matching number < 10."""
import sys, networkx as nx
tot = bad = 0; minnu = 99
for line in sys.stdin:
    R = nx.from_graph6_bytes(line.strip().encode()); tot += 1
    nu = len(nx.max_weight_matching(R, maxcardinality=True)); minnu = min(minnu, nu)
    L = nx.line_graph(R)
    assert nx.check_planarity(L)[0]
    assert all(len(set(L[a]) & set(L[b])) < 2 for a in L for b in L if a < b)  # C4-free
    if nu < 10: bad += 1
print(f"root20 planar cubic girth>=5 n=20: roots={tot} min_matching={minnu} roots_with_nu<10={bad}")
