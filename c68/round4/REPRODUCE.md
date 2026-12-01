# Reproduction Guide (C68 Round 4)

All commands assume the working directory is `c68/round4/` and Python 3 with `python-flint` is available as `$PY` (e.g. `python3`).

## 1. Verify certificate integrity and exact margins

```bash
shasum -a 256 certificates/record_0.4519.json
# Expected: bfc702aeef02b7481fb712e3e8b529266ca3c868387da89eaf1bd8831d3c6050

"$PY" comparison.py
```

## 2. Build and run Kirschenman's unmodified `verify_mpfr` (external source, not shipped)

Clone Kirschenman's repository at the pinned commit `b3346b5b39db17316d0fc4bc799b99a8bc1ef86b` into a separate directory (for example `/tmp/kir2026`) and compile per its `replay.sh`:

```bash
git clone https://github.com/willk30/optimization-certificates.git /tmp/kir2026
git -C /tmp/kir2026 checkout b3346b5b39db17316d0fc4bc799b99a8bc1ef86b
BREW_PREFIX="${HOMEBREW_PREFIX:-/opt/homebrew}"
cc -O3 -Wall -Wextra -I"$BREW_PREFIX/include" \
  /tmp/kir2026/c68-korenblum-lower/verify_mpfr.c \
  -L"$BREW_PREFIX/lib" -lmpfr -lgmp -lm \
  -o /tmp/kir2026/c68-korenblum-lower/verify_mpfr

/tmp/kir2026/c68-korenblum-lower/verify_mpfr certificates/record_0.4519.json
```

Expected: `[MPFR-320 PASS] record_0.4519`, `M1_min_rel=+1.760e-06 (k=8512)`, `M2_min_rel=+8.632e-07 (k=5027)`, `K2_tail_ratio=5.759e-05`, `min_delta_margin=+5.516e-06`.

## 3. Run the separately written Arb-320 checker

```bash
VERIFY_WORKERS=4 "$PY" verify_arb320.py certificates/record_0.4519.json
```

Expected: `[ARB-320 PASS] record_0.4519` with identical moment margins and tail ratio.

## 4. Run the 12-case negative-control suite

```bash
"$PY" run_controls_r4.py certificates/record_0.4519.json \
  --mpfr /tmp/kir2026/c68-korenblum-lower/verify_mpfr \
  --cal446 /tmp/kir2026/c68-korenblum-lower/certificates/cal_kirszbraun_0.446.json \
  --workers 4
```

Expected: `12/12 rejected by BOTH Verifier A (Arb-320) and Verifier B (MPFR-320)`. (Without `--mpfr` and `--cal446`, runs the 11 controls derived from `record_0.4519.json` on `verify_arb320.py`.)

## 5. Run the clean-room AI referee 6's own interval-only checker (Parts (a) and (b))

```bash
"$PY" -I referee/src/part_a.py certificates/record_0.4519.json
for J in 1 2 3 4 5; do
  "$PY" -I referee/src/run_mj.py certificates/record_0.4519.json "$J" 12 1/2 "/tmp/ref6_mj_atom${J}.json"
done
```

Expected: all 25 checks in `part_a.py` PASS (structure, $\tilde{\tau}_j^2$, tail slope, $M_0$, $M_1$ for $1 \le k < 17515$ plus $K_1$ tail, $M_2$ for $1 \le k < 27333$ plus $K_2$ tail), and all five Minkowski–Jensen atoms return `"certified": true`. See [referee/README.md](referee/README.md) and [referee/REFEREE.md](referee/REFEREE.md).
