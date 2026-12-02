# Replaying the certificate

Start in this packet directory on macOS with a C11 compiler supporting signed 128-bit integers, Homebrew GMP and Python with python-flint and NumPy. Use a fresh scratch directory. The three invocations run sequentially. On a shell already at nice 10, omit the additional nice adjustment below.

```sh
set -eu
packet=$(pwd)
(cd certificates && shasum -a 256 -c SHA256SUMS)
mkdir replay-work
cd replay-work
git clone --filter=blob:none --no-checkout https://github.com/willk30/optimization-certificates.git upstream
git -C upstream sparse-checkout init --cone
git -C upstream sparse-checkout set c41b-upper
git -C upstream checkout --detach 621a2b015a687491d4b30f5d428d61a380baf2cf
git -C upstream diff --exit-code HEAD -- c41b-upper/verify
gmp=$(brew --prefix gmp)
cp "$packet/referee/check.py" "$packet/referee/geometry.c" "$packet/referee/controls.py" .
cc -std=c11 -O3 -Wall -Wextra -Werror -I"$gmp/include" -L"$gmp/lib" geometry.c -lgmp -o geometry
cc -O2 -I"$gmp/include" -L"$gmp/lib" upstream/c41b-upper/verify/verifier2.c -lgmp -lz -o kir-gmp
cert="$packet/certificates/cert.json"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
nice -n 10 /usr/bin/time -l python3 upstream/c41b-upper/verify/verifier1.py "$cert" --jobs 8
nice -n 10 /usr/bin/time -l ./kir-gmp "$cert" --jobs 8
nice -n 10 /usr/bin/time -l python3 check.py "$cert"
nice -n 10 python3 controls.py "$cert"
(cd upstream/c41b-upper/results && shasum -a 256 -c SHA256SUMS)
nice -n 10 /usr/bin/time -l python3 check.py upstream/c41b-upper/results/cert.json
(cd "$packet/certificates" && shasum -a 256 -c SHA256SUMS)
```

A complete positive run prints ACCEPT and exits zero. The referee log also gives the largest returned rational and its one-based leaf index. The controls driver expects nine explicit rejections, including the lower target and the structurally valid collapsed tree. The Python CLI, which allocates leaf indices round-robin, reports progress for worker zero only. Its final ACCEPT tests the sum of the leaf counts from all workers.
