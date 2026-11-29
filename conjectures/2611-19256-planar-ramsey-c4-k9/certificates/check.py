#!/usr/bin/env python3
"""Check exact graph witnesses using only the Python standard library."""

import argparse
from functools import lru_cache
import itertools
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(path, expected):
    raw = json.loads(path.read_text())
    rotation = raw["rotation"]
    n = len(rotation)
    require(n > 0, "empty witness")
    edges = set()
    for edge in raw["edges"]:
        require(len(edge) == 2 and all(type(v) is int for v in edge), "invalid edge")
        u, v = sorted(edge)
        require(0 <= u < v < n and (u, v) not in edges, "loop, duplicate, or invalid edge")
        edges.add((u, v))
    adjacency = [set() for _ in rotation]
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)
    for neighbors, order in zip(adjacency, rotation):
        require(all(type(v) is int for v in order), "invalid rotation entry")
        require(len(order) == len(neighbors) and set(order) == neighbors, "rotation disagrees with edges")
    for u, v in itertools.combinations(range(n), 2):
        require(len(adjacency[u] & adjacency[v]) < 2, f"4-cycle with opposite vertices {u}, {v}")

    # The face permutation sends (u,v) to (v, predecessor of u around v).
    # Each connected orientable rotation system is spherical iff V-E+F=2.
    step = {}
    for v, order in enumerate(rotation):
        for index, u in enumerate(order):
            step[u, v] = (v, order[index - 1])
    darts = set(step)
    unseen = set(range(n))
    faces = 0
    while unseen:
        root = unseen.pop()
        component = [root]
        for u in component:
            for v in adjacency[u] & unseen:
                unseen.remove(v)
                component.append(v)
        degree_sum = sum(len(adjacency[v]) for v in component)
        count = int(degree_sum == 0)
        for u in component:
            for v in adjacency[u]:
                dart = start = (u, v)
                if start in darts:
                    count += 1
                    while dart in darts:
                        darts.remove(dart)
                        dart = step[dart]
                    require(dart == start, "invalid face permutation")
        require(len(component) - degree_sum // 2 + count == 2, "rotation is not spherical")
        faces += count

    witness = raw["independent_set"]
    require(all(type(v) is int and 0 <= v < n for v in witness), "invalid independent set vertex")
    require(len(witness) == len(set(witness)), "duplicate independent set vertex")
    require(all(v not in adjacency[u] for u, v in itertools.combinations(witness, 2)),
            "claimed independent set contains an edge")

    # Try every increasing compatible sequence of size len(witness)+1.
    # Any larger independent set would contain one of this size.
    neighbor_bits = [sum(1 << w for w in neighbors) for neighbors in adjacency]

    @lru_cache(maxsize=32768)
    def contains_larger(remaining, need):
        if not need:
            return True
        while remaining.bit_count() >= need:
            vertex = remaining & -remaining
            remaining ^= vertex
            index = vertex.bit_length() - 1
            if contains_larger(remaining & ~neighbor_bits[index], need - 1):
                return True
        return False

    alpha = len(witness)
    require(not contains_larger((1 << n) - 1, alpha + 1), "larger independent set exists")
    gap = 16 * alpha - 5 * n
    relation = "below" if gap < 0 else "equal" if gap == 0 else "above"
    require(expected is None or relation == expected, f"expected {expected}, found {relation}")
    print(f"ACCEPT {path} n={n} edges={len(edges)} faces={faces} alpha={alpha} "
          f"gap={gap} relation={relation}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", nargs="+", type=Path)
    parser.add_argument("--expect", choices=("below", "equal", "above"))
    args = parser.parse_args()
    try:
        for path in args.certificate:
            check(path, args.expect)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        parser.exit(1, f"REJECT {path}: {exc}\n")
