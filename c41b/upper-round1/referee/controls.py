"""Build altered public-format inputs in this job and replay all nine rejections."""
from pathlib import Path
import gzip
from hashlib import sha256
import json
import os
import subprocess
import sys


def main():
    source = Path(sys.argv[1]).resolve()
    original = json.loads(source.read_text(), parse_float=str)
    packed = (source.parent / original["tree_file"]).read_bytes()
    tree = gzip.decompress(packed)
    for case in ("low", "collapse", "angle"):
        cert = original.copy()
        directory = Path("controls") / case
        directory.mkdir(exist_ok=True, parents=True)
        altered = packed
        if case == "low":
            cert["T"], cert["T_decimal"] = "8633/5000", "1.7266"
        if case == "collapse":
            # Replace just the root's lower child and its descendants by a leaf.
            slots, cursor = 1, 1
            while slots:
                slots += 1 if tree[cursor] else -1
                cursor += 1
            raw = tree[:1] + bytes([0]) + tree[cursor:]
            altered = gzip.compress(raw, mtime=0)
            cert.update(n_nodes=len(raw), n_leaves=raw.count(0), tree_sha256=sha256(altered).hexdigest())
        if case == "angle":
            cert["constraints"] = [dict(row) for row in original["constraints"]]
            for row in cert["constraints"]:
                for axis in ("cos", "sin"):
                    if row[axis] == "705/1217":
                        row[axis] = "704/1217"
        (directory / cert["tree_file"]).write_bytes(altered)
        path = directory / "cert.json"
        # Retain the native JSON numeric type of the redundant decimal.
        decimal = cert["T_decimal"]
        content = json.dumps(cert, indent=1).replace('"T_decimal": "'+decimal+'"', '"T_decimal": '+decimal)
        path.write_text(content+'\n')
        commands = {
            "own": [sys.executable, "check.py", str(path)],
            "gmp": ["./kir-gmp", str(path), "--jobs", "1"],
            "flint": [sys.executable, "upstream/c41b-upper/verify/verifier1.py", str(path),
                      "--jobs", "1", "--quiet"],
        }
        for name, args in commands.items():
            result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                    env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1"})
            print(f"{case} {name}: exit={result.returncode}", flush=True)
            print(result.stdout, flush=True)
            if result.returncode != 1 or "REJECT" not in result.stdout:
                raise RuntimeError(f"unexpected result for {case}/{name}")


if __name__ == "__main__":
    main()
