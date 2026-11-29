#!/usr/bin/env python3
"""Turn a graph6 or logged edge list into a raw JSON witness."""

import argparse
import itertools
import json
from pathlib import Path
import re
import subprocess


def decode(row):
    n = ord(row[0]) - 63
    expected = 1 + (n * (n - 1) // 2 + 5) // 6
    if not 1 <= n <= 62 or len(row) != expected:
        raise ValueError("invalid graph6 size")
    edges = []
    for i, (u, v) in enumerate((u, v) for v in range(n) for u in range(v)):
        value = ord(row[1 + i // 6]) - 63
        if not 0 <= value <= 63:
            raise ValueError("invalid graph6 byte")
        if value & (1 << (5 - i % 6)):
            edges.append((u, v))
    return n, edges


def encode(n, edges):
    edges = {tuple(sorted(e)) for e in edges}
    bits = [int((u, v) in edges) for v in range(n) for u in range(v)]
    bits.extend([0] * (-len(bits) % 6))
    return chr(63 + n) + "".join(chr(63 + sum(bit << (5 - i) for i, bit in enumerate(bits[j:j+6])))
                                  for j in range(0, len(bits), 6))


def rotation(graph6):
    result = subprocess.run(["scratch/nauty2_9_3/planarg", "-qp"], check=True,
                            input=(graph6 + "\n").encode(), capture_output=True).stdout
    result = result.removeprefix(b">>planar_code<<")
    n = ord(graph6[0]) - 63
    if not result or result[0] != n:
        raise ValueError("no rotation for graph")
    rotation = [[v - 1 for v in row] for row in result[1:].split(b"\0")]
    if len(rotation) != n + 1 or rotation[-1]:
        raise ValueError("invalid planar_code record")
    return rotation[:-1]


def max_witness(n, edges, alpha):
    adjacency = [0] * n
    for u, v in edges:
        adjacency[u] |= 1 << v
        adjacency[v] |= 1 << u

    def choose(candidates, size):
        if not size:
            return []
        while candidates.bit_count() >= size:
            bit = candidates & -candidates
            candidates ^= bit
            vertex = bit.bit_length() - 1
            tail = choose(candidates & ~adjacency[vertex], size - 1)
            if tail is not None:
                return [vertex] + tail
        return None

    answer = choose((1 << n) - 1, alpha)
    if answer is None:
        raise ValueError("failed to find claimed independent set")
    return answer


def save(row, alpha, output):
    n, edges = decode(row)
    data = {"edges": sorted(edges), "rotation": rotation(row),
            "independent_set": max_witness(n, edges, alpha)}
    output.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--graph6")
    source.add_argument("--local-log", type=Path)
    source.add_argument("--catalog", type=Path)
    parser.add_argument("--alpha", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.local_log:
        records = re.findall(r"^best step=\d+ n=(\d+) alpha=(\d+) edges=\d+ gap=-?\d+ graph=([0-9,-]+)$",
                             args.local_log.read_text(), re.M)
        order, alpha, raw = records[-1]
        edges = [tuple(map(int, pair.split("-"))) for pair in raw.strip(",").split(",")]
        save(encode(int(order), edges), int(alpha), args.output)
    elif args.catalog:
        for i, row in enumerate(args.catalog.read_text().splitlines(), 1):
            output = args.output.with_name(f"{args.output.stem}-{i}{args.output.suffix}")
            save(row, args.alpha, output)
    else:
        save(args.graph6, args.alpha, args.output)


if __name__ == "__main__":
    main()
