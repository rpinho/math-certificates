"""Referee verifier front end. Build geometry.c as described in ../REPRODUCE.md."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys


def need(condition, message):
    if not condition:
        raise ValueError(message)


def lcm(*numbers):
    product = 1
    for number in numbers:
        product *= Q(number, product).numerator
    return product


def check(path):
    cert = json.loads(path.read_bytes(), parse_float=Q)
    target = Q(cert["T"])
    angles = [(Q(row["cos"]), Q(row["sin"])) for row in cert["constraints"]]
    need([row["type"] for row in cert["constraints"]] == list("LRLR"), "turn types")
    c, s = angles[0]
    need(0 < s <= c and c*c + s*s == 1, "positive, ordered unit vector")
    need(angles == [(c, s), (s, c), (s, c), (c, s)], "two complementary angles on both turns")
    need(target*s >= 1 and target*c >= 1, "strip and split window")
    box = [tuple(map(Q, pair)) for pair in cert["root_box"]]
    need(len(box) == 7 and all(len(ab) == 2 and ab[0] < ab[1] for ab in box), "root box")
    long_offset = (1+s+c)*c/s
    short_offset = (1+s+c)*s/c
    spans = [(long_offset, short_offset)]*2 + [(short_offset, long_offset)]*2
    for k, (left, right) in enumerate(spans):
        heights = (-s-c, Q(1)) if k % 2 == 0 else (Q(0), 1+s+c)
        need(box[2*k] == heights, "height limits")
        if k:
            lo, hi = box[2*k-1]
            need(lo <= target-right-spans[0][0] and hi >= spans[0][1]+left-target,
                 "horizontal extent")
    packed = (path.parent / cert["tree_file"]).read_bytes()
    need(sha256(packed).hexdigest() == cert["tree_sha256"], "tree hash")
    tree = gzip.decompress(packed)
    nodes, leaves = len(tree), tree.count(0)
    need(nodes == cert["n_nodes"] and leaves == cert["n_leaves"], "tree counts")
    # A common integer length unit for all midpoints, including leaf centres.
    # The geometry kernel also parses the entire tree, constructing the boxes.
    stack = [(0,)*7]
    deepest = 0
    for byte in tree:
        need(stack and byte <= 7, "invalid preorder")
        depth = stack.pop()
        if byte:
            child = list(depth)
            child[byte-1] += 1
            deepest = max(deepest, child[byte-1])
            stack.extend((tuple(child),)*2)
    need(not stack, "missing subtree")
    scale = lcm(*(v.denominator for ab in box for v in ab)) << (deepest+1)
    denom = lcm(c.denominator, s.denominator)
    # Clip to an enclosing rectangle, with strictly positive horizontal slack.
    fence = 2 + max(long_offset, short_offset).__ceil__()
    header = [str(target), str(scale), str(int(c*denom)), str(int(s*denom)),
              str(denom), str(fence), str(leaves)]
    header.extend(str(int(v*scale)) for ab in box for v in ab)
    payload = (" ".join(header) + "\n").encode() + tree
    print(f"root conditions pass; exact midpoint partition: {nodes} nodes, {leaves} leaves", flush=True)
    return subprocess.run([str(Path(__file__).resolve().with_name("geometry"))], input=payload).returncode


if __name__ == "__main__":
    try:
        sys.exit(check(Path(sys.argv[1])))
    except (OSError, ValueError, KeyError, IndexError) as exc:
        sys.exit(f"REJECT: {exc}")
