"""Exact evaluation: density = (R + B) / n^(t-1), r7 = 2^20 * density.

R = sum_e N_red[e] prod_l x_l^{e_l};  B = sum_e N_blue[e] prod_l (1 - x_l)^{e_l}.
Usage: evaluate.py NAME [x1 x2 ...]  (overrides variable values, for perturbation checks)
Reads out/NAME_red.json, out/NAME_blue.json, work/NAME_vars.json.
"""
import json, os, sys
from fractions import Fraction as Fr
from decimal import Decimal, getcontext

getcontext().prec = 50
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    red = json.load(open(os.path.join(ROOT, "out", f"{name}_red.json")))
    blue = json.load(open(os.path.join(ROOT, "out", f"{name}_blue.json")))
    var = json.load(open(os.path.join(ROOT, "work", f"{name}_vars.json")))
    return red, blue, var


def value(red, blue, xs):
    n = red["n"]
    t = red["t"]
    x = list(xs) + [Fr(0)] * (2 - len(xs))
    R = sum(int(c) * x[0] ** a * x[1] ** b for a, b, c in red["coeffs"])
    B = sum(int(c) * (1 - x[0]) ** a * (1 - x[1]) ** b for a, b, c in blue["coeffs"])
    dens = Fr(R + B, 1) / Fr(n) ** (t - 1)
    return R, B, dens


def dec(fr, k=40):
    return str((Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal(10) ** -k))


def main():
    name = sys.argv[1]
    red, blue, var = load(name)
    xs = [Fr(v) for v in (sys.argv[2:] or var["vars"])]
    R, B, dens = value(red, blue, xs)
    r7 = dens * 2 ** 20
    out = {"name": name, "vars": [str(v) for v in xs], "R": str(R), "B": str(B),
           "density": f"{dens.numerator}/{dens.denominator}", "r7": f"{r7.numerator}/{r7.denominator}",
           "r7_decimal": dec(r7), "red_terms": len(red["coeffs"]), "blue_terms": len(blue["coeffs"])}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
