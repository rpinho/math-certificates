#!/usr/bin/env python3
"""Make and test structured variants of Kelly et al. Figure 1."""

import argparse
import itertools as it
import json
from pathlib import Path

import networkx as nx


BASE = Path("certificates/kelly-figure1.json")


def kelly():
    raw = json.loads(BASE.read_text())
    graph = nx.Graph()
    graph.add_nodes_from(range(len(raw["rotation"])))
    graph.add_edges_from(raw["edges"])
    return graph


def has_c4(graph):
    for u, v in it.combinations(graph, 2):
        if len(graph[u].keys() & graph[v].keys()) >= 2:
            return True
    return False


def independent(graph):
    adjacency = [0] * len(graph)
    for u, v in graph.edges:
        adjacency[u] |= 1 << v
        adjacency[v] |= 1 << u

    def branch(remaining):
        if not remaining:
            return 0
        vertex = (remaining & -remaining).bit_length() - 1
        without = remaining & ~(1 << vertex)
        include = (1 << vertex) | branch(without & ~adjacency[vertex])
        exclude = branch(without)
        return max(include, exclude, key=int.bit_count)

    from functools import lru_cache
    branch = lru_cache(maxsize=None)(branch)
    chosen = branch((1 << len(graph)) - 1)
    return [v for v in graph if chosen >> v & 1]


def certificate(graph, output):
    graph = nx.convert_node_labels_to_integers(graph, ordering="sorted")
    if has_c4(graph):
        return "c4", None
    planar, embedding = nx.check_planarity(graph)
    if not planar:
        return "nonplanar", None
    witness = independent(graph)
    document = {"edges": sorted(tuple(sorted(e)) for e in graph.edges),
                "rotation": [list(embedding.neighbors_cw_order(v)) for v in range(len(graph))],
                "independent_set": witness}
    if output:
        output.write_text(json.dumps(document, separators=(",", ":")) + "\n")
    return "ok", (len(graph), len(witness), document)


def clique_sums(base, size):
    cliques = [s for s in it.combinations(base, size)
               if all(base.has_edge(u, v) for u, v in it.combinations(s, 2))]
    for first in cliques:
        for second in cliques:
            for mapped in it.permutations(first):
                mapping = {v: v + len(base) for v in base}
                mapping.update(zip(second, mapped))
                graph = base.copy()
                graph.add_edges_from((mapping[u], mapping[v]) for u, v in base.edges)
                yield graph


def splits(base, joined):
    new = len(base)
    for v in base:
        neighbors = list(base[v])
        for size in range(len(neighbors)):
            for moved in it.combinations(neighbors[1:], size):
                graph = base.copy()
                graph.add_node(new)
                for w in moved:
                    graph.remove_edge(v, w)
                    graph.add_edge(new, w)
                if joined:
                    graph.add_edge(v, new)
                yield graph


def twins(base, joined):
    for v in base:
        graph = base.copy()
        graph.add_edges_from((len(base), w) for w in base[v])
        if joined:
            graph.add_edge(v, len(base))
        yield graph


def run_family(name, graphs):
    counts = {"c4": 0, "nonplanar": 0, "ok": 0}
    best = float("inf")
    best_doc = None
    violations = 0
    for graph in graphs:
        status, result = certificate(graph, None)
        counts[status] += 1
        if result is None:
            continue
        n, alpha, document = result
        gap = 16 * alpha - 5 * n
        if gap < best:
            best = gap
            best_doc = document
            best_pair = (n, alpha)
        violations += gap < 0
    if best_doc:
        path = Path(f"certificates/{name}.json")
        path.write_text(json.dumps(best_doc, separators=(",", ":")) + "\n")
        n, alpha = best_pair
        summary = f" n={n} min_alpha={alpha} min_gap={best} witness={path}"
    else:
        summary = ""
    print(f"{name} checked={sum(counts.values())} ok={counts['ok']} c4={counts['c4']} "
          f"nonplanar={counts['nonplanar']} violations={violations}{summary}", flush=True)


def make_seed(order, output):
    base = kelly()
    graph = nx.Graph()
    q, r = divmod(order, 16)
    for _ in range(q):
        graph = nx.disjoint_union(graph, base)
    t, s = divmod(r, 3)
    for _ in range(t):
        graph = nx.disjoint_union(graph, nx.complete_graph(3))
    for _ in range(s):
        graph.add_node(len(graph))
    components = [min(comp) for comp in nx.connected_components(graph)]
    graph.add_edges_from(zip(components, components[1:]))
    with output.open("w") as handle:
        print(order, graph.number_of_edges(), file=handle)
        for u, v in graph.edges:
            print(u, v, file=handle)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.seed:
        make_seed(args.seed, args.output)
    else:
        base = kelly()
        for k in (1, 2, 3):
            run_family(f"clique-sum-{k}", clique_sums(base, k))
        for join in (False, True):
            run_family(f"vertex-split-{int(join)}", splits(base, join))
            run_family(f"vertex-twins-{int(join)}", twins(base, join))
