# Reproduction Guide (C47 Upper Round 1)

All commands below run from the root of this packet (`c47/upper-round1/`) using Python 3 with `python-flint` and `mpmath` installed.

## 1. Check certificate integrity and exact margins

```bash
shasum -a 256 certificates/C47-upper-new.json
# Expected: a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e

python3 comparison.py certificates/C47-upper-new.json
```

## 2. Replay Kirschenman's unmodified dual verifiers (full domain C1–C4)

Clone Will Kirschenman's external repository at the pinned commit (it is a source, never shipped inside this packet):

```bash
git clone https://github.com/willk30/optimization-certificates.git /tmp/kir2026
git -C /tmp/kir2026 checkout c1ead4cfdde623a57d3a60f8b8abe56337095927

python3 /tmp/kir2026/c47-upper/verify/verify_arb.py certificates/C47-upper-new.json
python3 /tmp/kir2026/c47-upper/verify/verify_mpmath.py certificates/C47-upper-new.json
```

Expected results:
- `verify_arb.py`: `ACCEPT`, half-mass `[3.590624918022182182258752852 +/- 7.64e-28]`, C4 `33248` boxes (max depth `9`).
- `verify_mpmath.py`: `ACCEPT`, half-mass enclosing `3.5906249180221821822587528523...`, C4 `41877` boxes (max depth `20`).

## 3. Replay the clean-room AI referee's own interval checker

Full-domain C1, C2, and C3 (exact `Fraction` + 128-bit `python-flint` Arb, zero floats):

```bash
python3 -I referee/check_c47u.py certificates/C47-upper-new.json --only C1,C2,C3 --workers 4
```

C4 on the seven knot cells near the origin certified by the referee (`(0,0)`, `(1,1)`, `(2,2)`, `(2,1)`, `(1,0)`, `(3,3)`, `(3,2)`):

```bash
python3 -I -c "
import sys
from multiprocessing import Pool
sys.path.insert(0, 'referee')
import check_c47u as C
P = C.load('certificates/C47-upper-new.json')
cells = [(0,0), (1,1), (2,2), (2,1), (1,0), (3,3), (3,2)]
with Pool(4, initializer=C.init_worker, initargs=(P,)) as pool:
    for res in pool.imap_unordered(C.c4_cell_job, [(i, j, 22) for i, j in cells], chunksize=1):
        print('C4cell', res, flush=True)
"
```

Expected results:
- C1 `ok: True` (`1184` cells, `2338` exact Bernstein boxes), C2 `ok: True` (`272` cells, `481` exact Bernstein boxes), C3 `ok: True` (half-mass `[3.590624918022182182258752852321472757 +/- 2.54e-37]`, slack `8.19778...e-8`).
- All 7 C4 cells return `True` with strictly positive lower bounds.

## 4. Recorded release validation outputs

Outputs and `/usr/bin/time -l` resource measurements from replaying the release copy are recorded in [release_validation/](release_validation/).
