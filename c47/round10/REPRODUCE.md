# Reproduce

Python 3.10 or later with the standard library only. Run from this folder (c47/round10), one command at a time. The exact verifier takes about 10 minutes and under 1 GB; the rejection controls take about 10 minutes, almost all in the raised-claim case.

```sh
export PYTHONDONTWRITEBYTECODE=1
C=certificates/c47_3537atoms_1.7070088508278.json
Q=71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000
shasum -a 256 -c SHA256SUMS
/usr/bin/time -l nice -n 10 python3 -I verify_exact.py $C --claim $Q --out release_validation/exact.json
mkdir -p logs
/usr/bin/time -l nice -n 10 python3 rejection_controls.py $C $Q
/usr/bin/time -l nice -n 10 python3 -I finite_instance.py $C release_validation/exact.json release_validation/finite.json --claim 1.7070088508278
/usr/bin/time -l nice -n 10 python3 -I check_c47.py $C --claim 1.7070088508278
python3 -I comparison.py
```

finite_instance.py reproduces certificates/finite_pinho.json byte for byte. rejection_controls.py writes seven corrupted certificates to certificates/controls/ (about 10 MB each, not shipped) and its result to logs/; every case must exit non-zero with FAIL.

Charles Weill's checker is not shipped here. To run it unmodified:

```sh
git clone https://github.com/cweill/c47-lower-bound /tmp/c47-weill && git -C /tmp/c47-weill checkout 0f9cffe50585f3d41cac46055f739dba47931c71
/usr/bin/time -l nice -n 10 python3 -I /tmp/c47-weill/independent_check.py $C
```

Its "L" field must equal Q. With the same pinned data checkout, run the current referee's baseline, candidate and controls on macOS:

```sh
bash referee/replay.sh /tmp/c47-weill
```

The script compares all three outputs in release_validation/ byte for byte with the original referee JSONs. It supplies the original relative input layout in a temporary directory and reads the candidate certificate from this packet. On other platforms the checkers use standard Python 3.10+; only the macOS timing wrapper needs adaptation.

verify_exact.py, rejection_controls.py and finite_instance.py are byte-identical to c47/round9 (SHA-256 in MANIFEST.json). Recorded outputs, times and peak memory are in release_validation/; release_validation/summary.json collects them.
