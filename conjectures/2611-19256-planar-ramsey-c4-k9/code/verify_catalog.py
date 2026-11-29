#!/usr/bin/env python3
"""Replay each catalog layer with the independent attachment enumerator."""
import argparse
import hashlib
from pathlib import Path
import re
import signal

from run import stop
from run_glue import ROOT, collect_rows, row_count, run_shards


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("--deadline", required=True, type=float)
    parser.add_argument("orders", nargs="*", type=int)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=1)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    work = Path("scratch/reference-catalog")
    logs = Path("logs/reference")
    work.mkdir(exist_ok=True)
    logs.mkdir(exist_ok=True)
    files = [path for path in sorted(ROOT.glob("n*-a*-d*.raw"))
             if re.fullmatch(r"n\d+-a\d+-d\d+", path.stem)]
    verified = 0
    for path in files:
        order, cap, degree = map(int, re.findall(r"\d+", path.stem))
        if args.orders and order not in args.orders:
            continue
        merged = ROOT / f"n{order:02d}-a{cap}.g6"
        if not merged.exists():
            continue
        core = ROOT / f"n{order-degree-1:02d}-a{cap-1}.g6"
        raw, err = work / path.name, logs / f"{path.stem}.log"
        command = ["scratch/verify-glue", str(order), str(cap), str(degree)]
        print(f"START {path.stem} from {core.name}", flush=True)
        run_shards(command, core, raw, err, args.deadline, args.workers)
        expected, _ = collect_rows(path, order)
        actual, raw_count = collect_rows(raw, order)
        summary = err.read_text().strip()
        print(summary, flush=True)
        match = re.search(r"cores=(\d+).*emitted=(\d+)", summary)
        if not match or int(match[1]) != row_count(core, order-degree-1) or int(match[2]) != raw_count:
            raise RuntimeError("independent run did not account for every input and output")
        if expected != actual:
            missing = len(expected - actual)
            additional = len(actual - expected)
            raise RuntimeError(f"{path.stem} canonical sets differ: missing={missing}, additional={additional}")
        digest = hashlib.sha256(b"".join(row + b"\n" for row in sorted(expected))).hexdigest()
        print(f"AGREE {path.stem} canonical={len(expected)} sha256={digest}", flush=True)
        verified += 1
    if not verified:
        raise RuntimeError("no completed production layers selected")
    print(f"REFERENCE COMPLETE layers={verified}", flush=True)


if __name__ == "__main__":
    main()
