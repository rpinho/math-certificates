#!/usr/bin/env python3
"""Exhaust the order-29 degree-two-core branch from its complete catalog."""
import argparse
from pathlib import Path
import re
import signal

from run import stop
from run_glue import row_count, run_file, run_shards


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("source", type=Path)
    parser.add_argument("--workers", choices=(1, 2, 3), type=int, default=3)
    parser.add_argument("--deadline", type=float, required=True)
    opts = parser.parse_args()
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    cores = row_count(opts.source, 25)
    print(f"START order=29 core_order=25 core_min_degree=2 inputs={cores}", flush=True)
    raw = Path("scratch/order29-degree2-core.raw")
    stats = Path("logs/order29-degree2-core-glue.log")
    run_shards(["scratch/glue", "29", "9", "3", "--unique", "--defer-planarity"],
               opts.source, raw, stats, opts.deadline, opts.workers)
    summary = stats.read_text().strip()
    print(summary, flush=True)
    match = re.search(r"cores=(\d+).*emitted=(\d+) early_hit=0$", summary)
    count = row_count(raw, 29)
    if not match or int(match[1]) != cores or int(match[2]) != count:
        raise RuntimeError("branch output does not match worker totals")
    checked = Path("scratch/order29-degree2-core.checked")
    checks = Path("logs/order29-degree2-core-checks.log")
    run_file(["scratch/collect", "29", "9"], raw, checked, checks, opts.deadline)
    if row_count(checked, 29) != count:
        raise RuntimeError("raw candidate independence or C4 check failed")
    print(checks.read_text().strip(), flush=True)
    planar = Path("scratch/order29-degree2-core.g6")
    filtered = Path("logs/order29-degree2-core-planarg.log")
    run_file(["scratch/nauty2_9_3/planarg"], checked, planar, filtered, opts.deadline)
    planar_count = row_count(planar, 29)
    log = filtered.read_text()
    report = re.search(r"\s(\d+) graphs read from stdin, (\d+) written", log)
    if not report or (int(report[1]), int(report[2])) != (count, planar_count):
        raise RuntimeError("planarity filter did not account for every candidate")
    print(f"DONE order=29 core_min_degree=2 examined_cores={cores} "
          f"candidate_rows={count} planar_candidates={planar_count}", flush=True)


if __name__ == "__main__":
    main()
