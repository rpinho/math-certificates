"""Run the MJ branch-and-bound for one atom: python -I src/run_mj.py CERT ATOM MBITS HOURS OUT.json [DELTA_OVERRIDE]"""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mj import *

cert_path, j, mb, hours, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Fraction(sys.argv[4]), sys.argv[5]
cert = load_cert(cert_path)
if len(sys.argv) > 6:                      # control: override delta_j
    cert["atoms"][j]["delta"] = Fraction(sys.argv[6])
t0 = now_s()
at = Atom(cert, j, M_bits=mb)
deadline = t0 + int(hours * 3600)
res = {"atom": j, "t": str(at.t), "eta": str(at.eta), "delta": str(at.delta), "M_bits": mb,
       "tt2": fstr(at.tt2, 15), "target_C": fstr(at.target, 15), "logT_hi": fstr(at.logT_hi, 15),
       "R0p": fstr(at.R0p, 15), "R_floor": fstr(at.Rf, 15), "cap_log_lb": fstr(at.cap_log_lb, 15)}
ok = True
lbs = [at.cap_log_lb]
for m in (2, 3):
    r = bnb(at, m, s0=max(at.M // 256, 2), smin=2, max_evals=10 ** 7, deadline=deadline)
    d = {"status": r["status"], "leaves": r.get("leaves"), "evals": r.get("evals")}
    if r.get("min_lb") is not None:
        lb = A(r["min_lb"]) / arb(2) ** SG
        d["min_log_lb"] = fstr(lb, 15)
        lbs.append(lb.lower())
    if r["status"] == "budget":
        d["worst_open_log_lb"] = fstr(A(r["worst"]) / arb(2) ** SG, 12)
        d["open"] = r["open"]
    if r["status"] not in ("certified", "all_pruned"):
        ok = False
    res[f"m{m}"] = d
    print(j, m, d, flush=True)
if ok:
    L = min(lbs, key=lambda x: x.mid())
    for x in lbs:
        if x < L:
            L = x
    res["C_MJ_lower"] = fstr(L.exp().lower(), 15)
    res["delta_max_certified"] = fstr((at.tt2.lower() * L.exp()).lower(), 15)
    res["delta_margin_abs"] = fstr((at.tt2.lower() * L.exp()).lower() - A(at.delta), 6)
res["certified"] = ok
res["seconds"] = int(now_s() - t0)
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1))
