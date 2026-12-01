"""Part (a): structure, tau_0, tail slope, M0, M1 (k<K1), M2 (k<K2) and both tails, in arb/Fraction.

usage: python -I src/part_a.py CERT.json   -> prints one line per check, exit 0 iff all pass
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from fractions import Fraction
from flint import arb
from core import A, load_cert, R0_of, fstr


def tilde_tau2(c, N, a):
    """Enclosure of tilde-tau_j^2 exactly as used by the MJ check (R0' = upper end of R0)."""
    r = A(a["t"]).sqrt()
    R0p = R0_of(c, r, N).upper()
    t0 = (R0p / 2).tanh()
    t0 = t0 * t0
    if a["delta"] == 0:
        return t0
    return 1 / (1 / t0 - A(a["eta"]))


def check(cert, out=print):
    res = []

    def rec(name, ok, info=""):
        res.append((name, bool(ok)))
        out(f"[{'PASS' if ok else 'FAIL'}] {name} {info}")

    c, R, R1, R2, Kt = cert["c"], cert["R"], cert["R1"], cert["R2"], cert["K_tail"]
    at = cert["atoms"]
    m = len(at)
    N, K1, K2 = cert["N"], cert["K1"], cert["K2"]
    # ---- structure (exact)
    rec("mode == minkowski_jensen", cert["mode"] == "minkowski_jensen")
    rec("c in [1/4,1)", Fraction(1, 4) <= c < 1, f"c={c}")
    rec("c^2 < R < R1 < R2 < 1", c * c < R < R1 < R2 < 1)
    rec("t_1 == c^2", at[0]["t"] == c * c, f"t1={at[0]['t']}")
    rec("t strictly increasing", all(at[i]["t"] < at[i + 1]["t"] for i in range(m - 1)))
    rec("t_m == R", at[-1]["t"] == R)
    rec("w_j > 0", all(a["w"] > 0 for a in at))
    rec("eta_j, delta_j >= 0", all(a["eta"] >= 0 and a["delta"] >= 0 for a in at))
    rec("eta_1 == delta_1 == 0", at[0]["eta"] == 0 and at[0]["delta"] == 0)
    rec("delta_j == 0 => eta_j == 0", all(a["eta"] == 0 for a in at if a["delta"] == 0))
    rec("delta_j > 0 => eta_j > 0", all(a["eta"] > 0 for a in at if a["delta"] > 0))
    rec("N >= 1, K1 >= 1, K2 >= 1, K_tail > 0", N >= 1 and K1 >= 1 and K2 >= 1 and Kt > 0)
    # ---- tilde tau^2
    ca = A(c)
    tt2 = [arb(1)]
    for a in at[1:]:
        tt2.append(tilde_tau2(ca, N, a))
    ok = all(0 < x.lower() and x.upper() < 1 for x in tt2[1:])
    rec("tilde tau_j^2 in (0,1) for j>=2", ok,
        " ".join(f"{i}:{fstr(x, 9)}" for i, x in enumerate(tt2) if i and at[i]["delta"] > 0))
    for i, a in enumerate(at):
        if a["delta"] > 0:
            r = A(a["t"]).sqrt()
            R0p = R0_of(ca, r, N).upper()
            t0 = (R0p / 2).tanh()
            rec(f"atom {i}: 1/tau0^2 - eta > 1", (1 / (t0 * t0) - A(a["eta"])).lower() > 1)
    # ---- tail slope, Lemma 6.2(1)
    pi = arb.pi()
    L = (1 / ca).log()
    umax = pi / (2 * L) * (1 / A(R)).log()
    ok_u = umax.lower() > 0 and umax.upper() < (pi / 2).lower()
    alpha0 = umax.sin() / umax * pi / (2 * L)
    s0 = (pi * pi / (2 * L)).sinh()
    beta0 = 1 / (s0 * s0) + 1 / (s0 * s0 + 1)
    su = umax.sin()
    gamma0 = (2 * beta0 / (1 + 2 * beta0 * su * su)).sqrt()
    ga = gamma0 * alpha0
    Klb = 2 * ga / (1 + ga * (1 - A(R)))
    rec("tail slope: Lemma 6.2(1) bound >= K_tail", ok_u and Klb.lower() >= A(Kt).upper(),
        f"bound={fstr(Klb, 12)} K_tail={fstr(A(Kt), 12)}")
    # ---- M0 (exact)
    sw = sum(a["w"] for a in at)
    sw2 = sum(a["w"] * (1 + a["delta"]) for a in at)
    rec("M0a: sum w <= R", sw <= R, f"sum w={qstr(sw)}")
    rec("M0b: sum w(1+delta) >= R", sw2 >= R, f"excess={qstr(sw2 - R)}")
    # ---- M1, k < K1
    w = [A(a["w"]) for a in at]
    t = [A(a["t"]) for a in at]
    Ra = A(R)
    pw = list(w)          # w_j t_j^k
    Rk1 = Ra              # R^{k+1}
    worst1 = None
    ok1 = True
    for k in range(1, K1):
        pw = [p * tj for p, tj in zip(pw, t)]
        Rk1 = Rk1 * Ra
        lhs = sum(pw)
        rhs = Rk1 / (k + 1)
        rel = (lhs - rhs) / rhs
        if rel.lower() <= 0:
            ok1 = False
        if worst1 is None or rel.lower() < worst1[0].lower():
            worst1 = (rel, k)
    rec(f"M1 for 1<=k<{K1}", ok1, f"min rel margin {fstr(worst1[0], 6)} at k={worst1[1]}")
    rec("M1 tail (Lemma 6.2(2)): w_m (K1+1) >= R", at[-1]["w"] * (K1 + 1) >= R,
        f"ratio={qstr(at[-1]['w'] * (K1 + 1) / R)}")
    # ---- M2, k < K2
    wt = [A(a["w"]) * x.upper() for a, x in zip(at, tt2)]
    pw = list(wt)
    Rk1 = Ra
    Rk2 = Ra * Ra
    Kta = A(Kt)
    worst2 = None
    ok2 = True
    for k in range(1, K2):
        pw = [p * tj for p, tj in zip(pw, t)]
        Rk1 = Rk1 * Ra
        Rk2 = Rk2 * Ra
        lhs = sum(pw)
        rhs = Rk1 / (k + 1) + Kta * ((1 - Rk1) / (k + 1) - (1 - Rk2) / (k + 2))
        rel = (rhs - lhs) / rhs
        if rel.lower() <= 0:
            ok2 = False
        if worst2 is None or rel.lower() < worst2[0].lower():
            worst2 = (rel, k)
    rec(f"M2 for 1<=k<{K2}", ok2, f"min rel margin {fstr(worst2[0], 6)} at k={worst2[1]}")
    # ---- K2 tail, Lemma 6.2(3)
    R1a = A(R1)
    lhs = sum(A(a["w"]) * (A(a["t"]) / R1a) ** K2 for a in at)
    rhs = Kta * (A(R2) - R1a) * (1 - A(R2))
    rec("M2 tail (Lemma 6.2(3))", lhs.upper() < rhs.lower(), f"ratio={fstr(lhs / rhs, 6)}")
    return all(ok for _, ok in res), res


def qstr(q):
    """Display a Fraction via arb's decimal conversion."""
    return fstr(A(q), 12)


if __name__ == "__main__":
    cert = load_cert(sys.argv[1])
    ok, _ = check(cert)
    print("PART_A:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
