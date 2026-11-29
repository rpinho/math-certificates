"""Count graphs in a graph6 stream that networkx's LR test finds planar (planarg cross-check)."""
import sys, networkx as nx
tot = pl = 0
out = open(sys.argv[1], "w") if len(sys.argv) > 1 else None
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    tot += 1
    G = nx.from_graph6_bytes(line.encode())
    if nx.check_planarity(G)[0]:
        pl += 1
        if out: out.write(line + "\n")
print(f"lr_check total={tot} planar={pl}")
