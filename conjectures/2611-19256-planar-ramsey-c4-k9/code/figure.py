#!/usr/bin/env python3
"""Recover Kelly et al. Figure 1's graph from the public arXiv SVG."""

import itertools
import json
import math
import re
import sys
import xml.etree.ElementTree as ET


def figure(path):
    paths = list(ET.parse(path).getroot())
    number = r"-?(?:\d*\.\d+|\d+\.?\d*)"
    centers = []
    for element in paths:
        curve = element.attrib["d"]
        if "Z" in curve and "fill" not in element.attrib:
            tail = curve.split("ZM")[1]
            centers.append(tuple(map(float, re.findall(number, tail))))
    if len(centers) != 16 or len(set(centers)) != 16:
        raise ValueError("expected 16 unique vertex paths")
    clockwise_angles = [{} for _ in centers]
    edges = []
    for element in paths:
        curve = element.attrib["d"]
        if "Z" in curve:
            continue
        for segment in curve.split("M")[1:]:
            coords = list(map(float, re.findall(number, segment)))
            operation = re.search("[CHV]", segment)
            size = {"C": 8, "H": 3, "V": 3}.get(operation[0], 4) if operation else 4
            if len(coords) != size:
                raise ValueError(f"unexpected edge path {segment}")
            start = tuple(coords[:2])
            end = tuple(coords[-2:])
            if operation and operation[0] == "H":
                end = (coords[2], coords[1])
            if operation and operation[0] == "V":
                end = (coords[0], coords[2])
            u, v = (min(range(len(centers)), key=lambda i: math.dist(p, centers[i]))
                    for p in (start, end))
            if u == v or max(math.dist(start, centers[u]), math.dist(end, centers[v])) > 2.5:
                raise ValueError(f"unmatched edge endpoint in {segment}")
            edges.append(tuple(sorted((u, v))))
            for i, j, p in ((u, v, start), (v, u, end)):
                x, y = centers[i]
                clockwise_angles[i][j] = math.atan2(p[1] - y, p[0] - x)
    if len(edges) != len(set(edges)):
        raise ValueError("duplicate edge path")
    adjacency = set(edges)
    witness = next(s for s in itertools.combinations(range(len(centers)), 5)
                   if all(e not in adjacency for e in itertools.combinations(s, 2)))
    return {"edges": sorted(edges),
            "rotation": [sorted(a, key=a.get) for a in clockwise_angles],
            "independent_set": witness}


if __name__ == "__main__":
    print(json.dumps(figure(sys.argv[1]), separators=(",", ":")))
