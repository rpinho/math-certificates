#!/usr/bin/env python3
"""Search deterministically sampled cores from the remaining order-29 branch."""

import argparse
from pathlib import Path
import re
import signal

from run import stop
from run_glue import row_count, run_shards, sort_catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--workers", choices=(1, 2, 3), type=int, default=3)
    parser.add_argument("--deadline", type=float, required=True)
    opts = parser.parse_args()
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    sample_size = 1_000_000
    sample = Path("scratch/sampled-order21.g6")
    with opts.catalog.open("rb") as source, sample.open("wb") as output:
        width = len(source.readline())
        total, remainder = divmod(opts.catalog.stat().st_size, width)
        if remainder or total < sample_size:
            raise ValueError("expected a complete catalog with at least a million rows")
        for j in range(sample_size):
            source.seek((j * total // sample_size) * width)
            output.write(source.readline())
    if row_count(sample, 21) != sample_size:
        raise RuntimeError("sample size discrepancy")

    raw = Path("scratch/sampled-order25.raw")
    error_log = Path("logs/sampled-order25-glue.log")
    print(f"START order=25 sampled_order21_cores={sample_size} source_count={total}", flush=True)
    run_shards(["scratch/glue", "25", "8", "3", "--unique"], sample,
               raw, error_log, opts.deadline, opts.workers)
    summary = error_log.read_text().strip()
    print(summary, flush=True)
    count = row_count(raw, 25)
    match = re.search(r"cores=(\d+).*emitted=(\d+) early_hit=0$", summary)
    if not match or (int(match[1]), int(match[2])) != (sample_size, count):
        raise RuntimeError("sample extension did not account for all records")

    cores = Path("scratch/sampled-order25.g6")
    sort_catalog([raw], cores, opts.deadline)
    count = row_count(cores, 25)
    hits = Path("scratch/sampled-order29.g6")
    error_log = Path("logs/sampled-order29-glue.log")
    print(f"START order=29 sampled_order25_cores={count}", flush=True)
    run_shards(["scratch/glue", "29", "9", "3", "--unique", "--stop-on-hit"],
               cores, hits, error_log, opts.deadline, opts.workers)
    summary = error_log.read_text().strip()
    print(summary, flush=True)
    found = row_count(hits, 29)
    match = re.search(r"cores=(\d+).*emitted=(\d+) early_hit=(\d+)$", summary)
    if not match or int(match[2]) != found or (not found and int(match[1]) != count):
        raise RuntimeError("final sample did not account for all records")
    print(f"DONE sampled_input={sample_size} unique_order25_cores={count} candidates={found}", flush=True)


if __name__ == "__main__":
    main()
