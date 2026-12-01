# Reproduction Guide (C13b Lower Bound Round 2)

All commands below run from the root of this packet (`c13b/round2/`). Requirements: Python 3 with `python-flint` ($\ge 0.6$), a C compiler, and GMP/MPFR headers and libraries.

The gzipped certificate [certificates/cert_c3579_083670.bin.gz](certificates/cert_c3579_083670.bin.gz) is 84,394,808 bytes (under GitHub's 100 MB file limit) and is shipped directly in the repository without splitting. Decompress it into a local working directory (not `/tmp` if space is constrained; the uncompressed file is 858,154,897 bytes) and remove the decompressed copy when done.

## 1. Check certificate integrity and exact rational margins

```bash
shasum -a 256 certificates/cert_c3579_083670.bin.gz certificates/cert_c3579_083670.hdr.json
# Expected:
# dd89178090acc6d68d1d6ecf4249ae3b8d398507964869f2c70de35e826baf73  certificates/cert_c3579_083670.bin.gz
# 191342fc774288cfd920603f98c6fc1578eeb75abc8ff8657456efd0c4140637  certificates/cert_c3579_083670.hdr.json

python3 comparison.py certificates/cert_c3579_083670.hdr.json
```

## 2. Decompress the certificate locally

```bash
mkdir -p ./work
gunzip -c certificates/cert_c3579_083670.bin.gz > ./work/cert.bin
```

## 3. Replay the clean-room AI referee's own interval checker

Float-free `Fraction` + 128-bit `python-flint` Arb checker ([referee/referee_check.py](referee/referee_check.py)):

```bash
python3 -I referee/referee_check.py certificates/cert_c3579_083670.hdr.json ./work/cert.bin --procs 6
```

Expected result: `PASS`, 4,864,799 nodes, 2,432,400 leaves (0 excluded, 0 failures), exact partition $\sum 2^{-\text{depth}} = 1$, minimum certified leaf bound `0.8367002002470554` (margin `2.0025e-7` over `8367/10000`).

## 4. Replay Kirschenman's unmodified Arb and MPFR verifiers

Clone Will Kirschenman's external repository at the pinned commit (it is an external source, never shipped inside this packet) and build `verify_mpfr` as in its `verify/replay.sh`:

```bash
git clone https://github.com/willk30/optimization-certificates.git ./work/kir2026
git -C ./work/kir2026 checkout c6c6d4ebd679498c44b696d068f20d947310f642

python3 -I ./work/kir2026/c13b-lower/verify/verify_arb.py \
  certificates/cert_c3579_083670.hdr.json ./work/cert.bin --procs 6

cc -O2 -o ./work/verify_mpfr ./work/kir2026/c13b-lower/verify/verify_mpfr.c \
  -I/opt/homebrew/include -L/opt/homebrew/lib -lmpfr -lgmp -lpthread
./work/verify_mpfr certificates/cert_c3579_083670.hdr.json ./work/cert.bin 6
```

(On Linux, omit the `/opt/homebrew` flags or point `-I`/`-L` to your GMP/MPFR prefix.)

Expected results:
- `verify_arb.py`: `PASS`, 4,864,799 nodes, 2,432,400 leaves, 0 failures, minimum leaf bound `0.8367002002470554`.
- `verify_mpfr`: `PASS`, 2,432,400 leaves, 0 failures, minimum leaf bound `0.836700200247`.

## 5. Clean up the decompressed copy

```bash
rm -rf ./work
```

## 6. Recorded release validation outputs

Outputs and `/usr/bin/time -l` resource measurements from replaying the release copy are recorded in [release_validation/](release_validation/). Producer archival material (`verify_indep.c`, `run_controls.py`, and producer logs) is preserved in [producer/](producer/) but is not part of the release replay path.
