"""Clean-room core for the C68 referee-6 check.

Arithmetic: python-flint arb at 256+ bits and exact Fractions/fmpq/ints only.
Formulas follow Kirschenman's PROOF.md (pinned commit b3346b5b) sections 3-6.
"""
import json
from fractions import Fraction
from flint import arb, fmpq, ctx

PREC = 256
ctx.prec = PREC


def A(q):
    """Exact rational (Fraction or int) -> exact arb."""
    q = Fraction(q)
    return arb(fmpq(q.numerator, q.denominator))


def load_cert(path):
    with open(path) as fh:
        d = json.load(fh)
    F = Fraction
    cert = {
        "c": F(d["c"]), "R": F(d["R"]), "R1": F(d["R1"]), "R2": F(d["R2"]),
        "K_tail": F(d["K_tail"]), "K1": int(d["K1"]), "K2": int(d["K2"]),
        "N": int(d["N_green"]), "mode": d["mode"],
        "atoms": [{k: F(a[k]) for k in ("t", "w", "eta", "delta")} for a in d["atoms"]],
        "extra_keys": sorted(set(d) - {"c", "R", "R1", "R2", "K_tail", "K1", "K2",
                                       "N_green", "mode", "atoms"}),
    }
    return cert


def gA_N(c, r, ra, dphi, N):
    """Partial-sum Green's function g_A^{(N)}(r e^{i dphi}, ra), PROOF.md (3.x)."""
    pi = arb.pi()
    L = (1 / c).log()
    x = pi * (r / c).log() / L
    xa = pi * (ra / c).log() / L
    T = 2 * pi * pi / L
    dy0 = pi * dphi / L
    s_ = ((x + xa) / 2).sin(); ss = s_ * s_
    s_ = ((x - xa) / 2).sin(); sd = s_ * s_
    acc = arb(0)
    for n in range(-N, N + 1):
        s_ = ((dy0 + n * T) / 2).sinh(); sh2 = s_ * s_
        acc += ((sh2 + ss) / (sh2 + sd)).log()
    return acc / 2


def G_refl(c, r, N):
    """g_A^{(N)}(r e^{i pi}, c/r): theta-independent part of G_N."""
    return gA_N(c, r, c / r, arb.pi(), N)


def coshD(c, r, theta, N, Gr=None):
    """cosh D_A^{(N)}(r; theta) = coth(G_N(theta)), theta in (0, pi]."""
    if Gr is None:
        Gr = G_refl(c, r, N)
    G = gA_N(c, r, r, theta, N) + Gr
    return G.coth()


def R0_of(c, r, N):
    """R0^{(N)}(r) = D_A^{(N)}(r; pi)/2 = artanh(exp(-G_N(pi)))."""
    G = gA_N(c, r, r, arb.pi(), N) + G_refl(c, r, N)
    return (-G).exp().atanh()


def fstr(x, n=12):
    return x.str(n, radius=False) if isinstance(x, arb) else str(x)


def now_s():
    """Integer wall clock in seconds (no float clock)."""
    from time import monotonic_ns
    return monotonic_ns() // 10 ** 9
