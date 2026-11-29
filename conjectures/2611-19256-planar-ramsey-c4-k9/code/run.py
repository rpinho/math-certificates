#!/usr/bin/env python3
"""Stream one order at a time. A completed order has a DONE line."""

import argparse
import datetime as dt
import os
from pathlib import Path
import re
import signal
import subprocess
import time


def stop(signum, frame):
    raise InterruptedError(signal.Signals(signum).name)


def terminate(children):
    for child in children:
        if child.poll() is None:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    for child in children:
        child.wait()


def pipeline(commands, paths, deadline):
    children = []
    generic = Path("logs/worker-pids.log")
    with paths[0].open("w") as output, paths[1].open("w") as errors:
        try:
            for index, command in enumerate(commands):
                previous = children[-1].stdout if children else subprocess.DEVNULL
                capture = output if index == len(commands) - 1 else subprocess.PIPE
                child = subprocess.Popen(["nice", "-n", "10", *command],
                                         stdin=previous, stdout=capture, stderr=errors,
                                         start_new_session=True)
                if children:
                    previous.close()
                children.append(child)
                with generic.open("a") as log:
                    print(f"start {child.pid} {paths[0].name} {Path(command[0]).name}", file=log)
            while True:
                remaining = deadline - time.time()
                if remaining < 2:
                    raise TimeoutError("deadline reached")
                codes = [child.poll() for child in children]
                if all(code is not None for code in codes):
                    if any(codes):
                        raise RuntimeError(f"stage exit codes {codes}")
                    return
                time.sleep(min(0.5, remaining - 1))
        finally:
            terminate(children)
            with generic.open("a") as log:
                for child in children:
                    print(f"reaped {child.pid} exit={child.returncode}", file=log)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("first", type=int)
    parser.add_argument("last", type=int)
    parser.add_argument("--deadline", type=float, required=True, help="absolute Unix time")
    opts = parser.parse_args()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    check = time.monotonic()
    for n in range(opts.first, opts.last + 1):
        begin = time.monotonic()
        stem = f"standard-{n:02d}"
        paths = [Path(f"logs/{stem}.{suffix}") for suffix in ("out", "err")]
        commands = [
            ["scratch/nauty2_9_3/geng", "-cf", str(n)],
            ["scratch/nauty2_9_3/planarg"],
            ["scratch/scan", str(n)],
        ]
        try:
            print(f"START {stem}", flush=True)
            pipeline(commands, paths, opts.deadline)
            out, err = (path.read_text() for path in paths)
            scanned = re.search(rf"^scan n={n} planar=(\d+) .*violations=(\d+) ", out, re.M)
            generated = re.search(r"^>Z (\d+) graphs generated", err, re.M)
            filtered = re.search(r"^>Z\s+(\d+) graphs read from stdin, (\d+) written", err, re.M)
            if not (scanned and generated and filtered):
                raise RuntimeError("missing generator, filter, or search summary")
            if generated[1] != filtered[1] or filtered[2] != scanned[1]:
                raise RuntimeError("stage counts disagree")
            print(f"DONE {stem} generated={generated[1]} planar={scanned[1]} "
                  f"violations={scanned[2]} seconds={time.monotonic() - begin:.2f}", flush=True)
            if int(scanned[2]):
                return
            if time.monotonic() - check >= 2700:
                stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                with Path("STATUS.md").open("a") as status:
                    print(f"{stamp}: Standard enumeration complete through order {n}. "
                          f"Next: order {n+1}.", file=status)
                check = time.monotonic()
        except (InterruptedError, RuntimeError, TimeoutError) as exc:
            print(f"INCOMPLETE {stem} {exc}", flush=True)
            return


if __name__ == "__main__":
    main()
