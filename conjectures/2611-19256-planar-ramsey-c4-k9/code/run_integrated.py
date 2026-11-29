#!/usr/bin/env python3
"""Run fixed geng residue classes under a common deadline."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import signal
import subprocess
import time

from run import stop, terminate


def scan_order(n, workers, mode, deadline, extra_flags, tag):
    active = []
    logs = []
    stem = f"{tag}-{n:02d}"
    began = last_checkpoint = time.monotonic()
    try:
        for residue in range(workers):
            path = Path(f"logs/{stem}-{residue}.log")
            with path.open("w") as log:
                command = [f"scratch/enumerate-{mode}", "-cf", *extra_flags,
                           str(n), f"{residue}/{workers}"]
                print("COMMAND", *command, file=log, flush=True)
                child = subprocess.Popen(["nice", "-n", "10", *command], stdout=log,
                                         stderr=subprocess.STDOUT, start_new_session=True)
            active.append(child)
            logs.append(path)
            with Path("logs/worker-pids.log").open("a") as pids:
                print(f"start {child.pid} {path.name} enumerate-{mode}", file=pids)
        while time.time() < deadline - 2:
            if all(child.poll() is not None for child in active):
                break
            time.sleep(1)
            if time.monotonic() - last_checkpoint > 1800:
                with Path("STATUS.md").open("a") as status:
                    print(datetime.now(timezone.utc).isoformat(timespec="seconds"),
                          f"{stem} running, {sum(ch.poll() == 0 for ch in active)}/{workers} "
                          "residues completed. Proceeding with the same fixed threshold.", file=status)
                last_checkpoint = time.monotonic()
    finally:
        terminate(active)
        with Path("logs/worker-pids.log").open("a") as pids:
            for child in active:
                print(f"reaped {child.pid} exit={child.returncode}", file=pids)

    total = generated = violations = seconds = 0
    histogram = {}
    finished = 0
    for child, path in zip(active, logs):
        content = path.read_text()
        row = re.search(r"^integrated generated=(\d+) planar=(\d+) min_alpha=(-?\d+) "
                        r"violations=(\d+) cpu=([0-9.]+) hist=([0-9:,]*)$", content, re.M)
        if child.returncode != 0 or not row:
            continue
        made, planar, _, bad = map(int, row.groups()[:4])
        stored = dict(tuple(map(int, term.split(":"))) for term in row[6].strip(",").split(",") if term)
        if sum(stored.values()) != planar or planar > made:
            raise RuntimeError(f"{path} summary mismatch")
        finished += 1
        generated += made
        total += planar
        violations += bad
        seconds += float(row[5])
        for k, value in stored.items():
            histogram[k] = histogram.get(k, 0) + value
    state = "DONE" if finished == workers else "INCOMPLETE"
    print(f"{state} {stem} shards={finished}/{workers} generated={generated} planar={total} "
          f"min_alpha={min(histogram, default=-1)} violations={violations} "
          f"cpu={seconds:.2f} seconds={time.monotonic() - began:.2f} hist={sorted(histogram.items())}",
          flush=True)
    if state == "DONE":
        with Path("STATUS.md").open("a") as status:
            print(f"{stem} completed {workers}/{workers} residues, {total} planar graphs, "
                  f"{violations} violations.", file=status)
    return state == "DONE" and not violations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("orders", nargs="+", type=int)
    parser.add_argument("--mode", choices=("full", "prune"), default="prune")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--tag", default="integrated")
    parser.add_argument("--flags", default="", help="extra geng switches, kept in one argument")
    parser.add_argument("--deadline", type=float, required=True, help="absolute Unix time")
    args = parser.parse_args()
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    for n in args.orders:
        try:
            if not scan_order(n, args.workers, args.mode, args.deadline, args.flags.split(), args.tag):
                return
        except InterruptedError as exc:
            print(f"INTERRUPTED {args.tag}-{n:02d} {exc}", flush=True)
            return


if __name__ == "__main__":
    main()
