import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from upper import *
from core import load_cert
cert = load_cert("cert/record_0.4519.json")
out = {}
for j in (1, 2, 3, 4, 5):
    at = Atom(cert, j, M_bits=12, log=lambda *a: None)
    v, R = best_upper(at)
    dup = (at.tt2.upper() * v.exp()).upper()
    out[j] = {"J_upper": fstr(v, 12), "logT": fstr(at.logT_hi, 12), "R_at": fstr(A(R), 10),
              "delta_upper_tt2C": fstr(dup, 12), "delta": fstr(A(at.delta), 12),
              "rel_headroom_upper": fstr((dup - A(at.delta)) / A(at.delta), 6)}
    print(j, out[j], flush=True)
json.dump(out, open("results/mj_upper.json", "w"), indent=1)
