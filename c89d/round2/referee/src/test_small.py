"""Compare k7count against brute.py on random small instances (n, t, L, diagonal)."""
import json, random, subprocess, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
cases = [  # (n, t)
    (8, 7), (16, 7), (16, 7), (32, 7), (64, 4), (64, 5), (128, 4), (256, 3), (128, 5),
]
random.seed(20261202)
fails = 0
for ci, (n, t) in enumerate(cases):
    for L in (0, 1, 2):
        for diag in (0, -1):
            # random symmetric-in-XOR types (type depends on difference only, automatically symmetric)
            probs = [0.55, 0.2, 0.15, 0.1][: L + 2]
            typ = [diag] + [random.choices([0, -1, 1, 2][: L + 2], probs)[0] for _ in range(n - 1)]
            fn = os.path.join(HERE, "..", "tests", f"case{ci}_L{L}_d{-diag}.txt")
            os.makedirs(os.path.dirname(fn), exist_ok=True)
            open(fn, "w").write(f"{n} {L}\n" + " ".join(map(str, typ)) + "\n")
            a = json.loads(subprocess.run([os.path.join(HERE, "k7count"), fn, "4", str(t)], capture_output=True, text=True, check=True).stdout)
            b = json.loads(subprocess.run([PY, os.path.join(HERE, "brute.py"), fn, str(t)], capture_output=True, text=True, check=True).stdout)
            ca = {(x[0], x[1]): int(x[2]) for x in a["coeffs"]}
            cb = {(x[0], x[1]): int(x[2]) for x in b["coeffs"]}
            ok = ca == cb
            fails += not ok
            print(f"n={n:4d} t={t} L={L} diag={'hard' if diag == 0 else 'absent'}: terms={len(cb):3d} total={sum(cb.values())} {'OK' if ok else 'MISMATCH'}", flush=True)
            if not ok:
                print("  k7count", sorted(ca.items())[:10]); print("  brute  ", sorted(cb.items())[:10])
print("FAILS", fails)
