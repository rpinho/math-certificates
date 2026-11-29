#!/usr/bin/env python3
"""Generate the recursive planar Ramsey catalogs under a hard deadline."""

import argparse
import hashlib
from pathlib import Path
import os
import re
import signal
import shutil
import subprocess
import tempfile
import time

from run import pipeline, stop, terminate


UPPER_ORDER = (0, 3, 6, 9, 12, 16, 19, 22, 25, 28)
ROOT = Path("scratch/glue-catalog")
LOG = Path("logs/glue")
NAUTY = Path("scratch/nauty2_9_3")


def run_file(command, source, output, errors, deadline):
    with source.open("rb") as inp, output.open("wb") as out, errors.open("w") as err:
        child = subprocess.Popen(["nice", "-n", "10", *command], stdin=inp, stdout=out,
                                 stderr=err, start_new_session=True)
        with Path("logs/worker-pids.log").open("a") as pids:
            print(f"start {child.pid} {output.name} {Path(command[0]).name}", file=pids)
        try:
            while child.poll() is None:
                if time.time() >= deadline - 2:
                    raise TimeoutError(f"{output.name} reached deadline")
                time.sleep(0.1)
            if child.returncode != 0:
                raise RuntimeError(f"{output.name} exit code {child.returncode}")
        finally:
            terminate([child])
            with Path("logs/worker-pids.log").open("a") as pids:
                print(f"reaped {child.pid} exit={child.returncode}", file=pids)


def run_shards(command, source, output, errors, deadline, workers, release=None):
    if workers == 1 or source.stat().st_size < 20_000:
        run_file(command, source, output, errors, deadline)
        return
    is_reference = Path(command[0]).name == "verify-glue"
    directories = Path("scratch/reference-parts" if is_reference else "scratch/glue-parts")
    directories.mkdir(exist_ok=True)
    inputs = [directories / f"{output.stem}-{j}.g6" for j in range(workers)]
    partials = [path.with_suffix(".raw") for path in inputs]
    logs = [errors.with_name(f"{errors.stem}-part{j}.log") for j in range(workers)]
    with source.open("rb") as rows:
        handles = [path.open("wb") for path in inputs]
        try:
            for i, row in enumerate(rows):
                handles[i % workers].write(row)
        finally:
            for handle in handles:
                handle.close()

    children = []
    try:
        while len(children) < workers or any(ch.poll() is None for ch in children):
            if time.time() >= deadline - 2:
                raise TimeoutError(f"{output.name} reached deadline")
            allowed = workers
            if release and (not release.exists() or "REFERENCE COMPLETE" not in release.read_text()):
                allowed = 1
            while len(children) < workers and sum(ch.poll() is None for ch in children) < allowed:
                i = len(children)
                inp, out, err = inputs[i], partials[i], logs[i]
                with inp.open("rb") as fi, out.open("wb") as fo, err.open("w") as fe:
                    child = subprocess.Popen(["nice", "-n", "10", *command], stdin=fi, stdout=fo,
                                             stderr=fe, start_new_session=True)
                children.append(child)
                with Path("logs/worker-pids.log").open("a") as pids:
                    print(f"start {child.pid} {out.name} {Path(command[0]).name}", file=pids)
            time.sleep(0.2)
        if any(child.returncode for child in children):
            raise RuntimeError(f"{output.name} shard exit codes {[child.returncode for child in children]}")
    finally:
        terminate(children)
        with Path("logs/worker-pids.log").open("a") as pids:
            for child in children:
                print(f"reaped {child.pid} exit={child.returncode}", file=pids)

    if is_reference:
        fields = ("cores", "examined", "emitted")
    else:
        fields = ("cores", "eligible", "unions", "assignments", "emitted", "early_hit")
    totals = dict.fromkeys(fields, 0)
    for log in logs:
        row = log.read_text().strip()
        found = dict(re.findall(r"(\w+)=(\d+)", row))
        if any(field not in found for field in fields):
            raise RuntimeError(f"{log.name} lacks final summary")
        for field in fields:
            totals[field] += int(found[field])
    with output.open("wb") as merged:
        for part in partials:
            with part.open("rb") as data:
                shutil.copyfileobj(data, merged)
    summary = " ".join(f"{field}={totals[field]}" for field in fields)
    n, cap, degree = command[1:4]
    prefix = "reference" if is_reference else "glue"
    errors.write_text(f"{prefix} n={n} cap={cap} d={degree} {summary}\n")
    for temporary in [*inputs, *partials]:
        temporary.unlink()



def graph_rows(path, n):
    length = 1 + (n * (n - 1) // 2 + 5) // 6
    with path.open("rb") as stream:
        for line in stream:
            if len(line) != length + 1 or line[0] != n + 63 or line[-1] != 10:
                raise RuntimeError(f"invalid graph6 output in {path}")
            yield line[:-1]


def collect_rows(path, n):
    unique, count = set(), 0
    for row in graph_rows(path, n):
        unique.add(row)
        count += 1
    return unique, count


def row_count(path, n):
    return sum(1 for _ in graph_rows(path, n))


def connected(row):
    n = row[0] - 63
    adjacency = [set() for _ in range(n)]
    k = 0
    for v in range(n):
        for u in range(v):
            if (row[1 + k // 6] - 63) & (1 << (5 - k % 6)):
                adjacency[u].add(v)
                adjacency[v].add(u)
            k += 1
    queue, reached = [0], {0}
    for vertex in queue:
        more = adjacency[vertex] - reached
        reached.update(more)
        queue.extend(more)
    return len(reached) == n


def record(destination, n, cap, rows, raw_count):
    digest = hashlib.sha256()
    with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as file:
        for row in sorted(rows):
            line = row + b"\n"
            digest.update(line)
            file.write(line)
        temporary = file.name
    os.replace(temporary, destination)
    count = sum(connected(row) for row in rows) if len(rows) < 1_000_000 else "untallied"
    print(f"COMPLETE n={n} cap={cap} unique={len(rows)} connected={count} "
          f"raw={raw_count} sha256={digest.hexdigest()}", flush=True)
    return destination


def sort_catalog(files, destination, deadline, merge=False):
    command = ["env", "LC_ALL=C", "sort", "--parallel=1", "-S", "256M",
               "-T", "scratch/tmp", "-u"]
    if merge:
        command.append("-m")
    command.extend(map(str, files))
    run_file(command, Path("/dev/null"), destination, LOG / f"{destination.stem}-sort.log", deadline)


def record_catalog(destination, n, cap, files, raw_count, deadline):
    temporary = destination.with_suffix(".tmp")
    sort_catalog(files, temporary, deadline, merge=True)
    digest = hashlib.sha256()
    count = 0
    connected_count = 0
    width = 2 + (n * (n - 1) // 2 + 5) // 6
    total = temporary.stat().st_size // width
    for row in graph_rows(temporary, n):
        count += 1
        digest.update(row + b"\n")
        if total < 1_000_000:
            connected_count += connected(row)
    os.replace(temporary, destination)
    display = connected_count if total < 1_000_000 else "untallied"
    print(f"COMPLETE n={n} cap={cap} unique={count} connected={display} "
          f"raw={raw_count} sha256={digest.hexdigest()}", flush=True)
    for file in files:
        file.unlink()
    return destination



def build(n, cap, deadline, reference=False, workers=1, release=None):
    suffix = "-direct" if reference else ""
    stem = f"n{n:02d}-a{cap}{suffix}"
    destination = ROOT / f"{stem}.g6"
    if destination.exists():
        return destination
    if deadline - time.time() < 2:
        raise TimeoutError("deadline")
    if n <= 13 or reference:
        raw, errors = ROOT / f"{stem}.raw", LOG / f"{stem}.log"
        # -l makes geng use the standard canonical graph6 labeling.
        pipeline([[str(NAUTY / "geng"), "-fl", str(n)], [str(NAUTY / "planarg")],
                  ["scratch/collect", str(n), str(cap)]], [raw, errors], deadline)
        rows, count = collect_rows(raw, n)
        reported = re.search(r"retained=(\d+)", errors.read_text())
        if not reported or int(reported[1]) != len(rows) or count != len(rows):
            raise RuntimeError(f"{stem} base generation discrepancy")
        return record(destination, n, cap, rows, count)

    sorted_files = []
    raw_count = 0
    for degree in range(4):
        core_order = n - degree - 1
        if core_order > UPPER_ORDER[cap - 1]:
            continue
        source = build(core_order, cap - 1, deadline, workers=workers, release=release)
        raw = ROOT / f"{stem}-d{degree}.raw"
        errors = LOG / f"{stem}-d{degree}.log"
        print(f"START n={n} cap={cap} d={degree} source={source.name}", flush=True)
        command = ["scratch/glue", str(n), str(cap), str(degree)]
        if workers > 1:
            command.append("--unique")
        if n > UPPER_ORDER[cap]:
            command.append("--stop-on-hit")
        if raw.exists() and errors.exists() and re.fullmatch(
                r"glue .* emitted=\d+ early_hit=0", errors.read_text().strip()):
            print(f"REUSE {raw.name} from completed run", flush=True)
        else:
            run_shards(command, source, raw, errors, deadline, workers, release)
        summary = errors.read_text().strip()
        print(summary, flush=True)
        count = row_count(raw, n)
        reported = re.search(r"emitted=(\d+)", summary)
        cores = re.search(r"cores=(\d+)", summary)
        if not reported or not cores or int(reported[1]) != count:
            raise RuntimeError(f"{stem} extension count discrepancy")
        if not count or n <= UPPER_ORDER[cap]:
            if int(cores[1]) != row_count(source, core_order):
                raise RuntimeError(f"{stem} input count discrepancy")
        sorted_degree = raw.with_suffix(".sorted")
        sort_catalog([raw], sorted_degree, deadline)
        sorted_files.append(sorted_degree)
        raw_count += count
        if count and n > UPPER_ORDER[cap]:
            first = next(graph_rows(sorted_degree, n))
            print(f"HIT n={n} cap={cap} d={degree} graph6={first.decode()}", flush=True)
            break
    return record_catalog(destination, n, cap, sorted_files, raw_count, deadline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job")
    parser.add_argument("order", type=int)
    parser.add_argument("cap", type=int)
    parser.add_argument("--deadline", type=float, required=True)
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--release", type=Path, help="use one worker until this reference log completes")
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    LOG.mkdir(exist_ok=True)
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    try:
        build(args.order, args.cap, args.deadline, args.direct, args.workers, args.release)
    except (TimeoutError, InterruptedError, RuntimeError) as exc:
        parser.exit(1, f"INCOMPLETE n={args.order} cap={args.cap}: {exc}\n")


if __name__ == "__main__":
    main()
