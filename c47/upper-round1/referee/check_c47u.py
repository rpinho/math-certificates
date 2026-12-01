#!/usr/bin/env python3
"""Clean-room referee checker for a C47 upper-bound certificate (Lin/Tomar/Kirschenman kernel).

Written from Tomar (v5, Sec. 2-3) and Kirschenman PROOF.md formulas, not from any producer code.
Arithmetic: fractions.Fraction (exact) and python-flint arb at 128 bits. No floats.

Checks (all on 0 <= v <= u by the symmetries of K0):
  C1  K0 >= 0                      (exact Bernstein of S + rational quadratic minorant of c*Psi)
  C2  K0 >= 1 on D = {u+v <= 1}    (same, triangle cells via Duffy map)
  C3  (1/2) int K0 < bound         (exact rational spline part + arb radial part)
  C4  A K0 >= 0 off axes and r=R   (mean-value form with interval gradient, adaptive quadtree)
Usage: python check_c47u.py CERT.json [--only C1,C2,C3,C4] [--workers N] [--maxdepth D]
"""
import json, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
import flint
from flint import arb

PREC = 128
flint.ctx.prec = PREC
W5 = (1, -4, 6, -4, 1)
BAS = [[Fr(1, 6), Fr(-3, 6), Fr(3, 6), Fr(-1, 6)], [Fr(4, 6), 0, Fr(-6, 6), Fr(3, 6)],
       [Fr(1, 6), Fr(3, 6), Fr(3, 6), Fr(-3, 6)], [0, 0, 0, Fr(1, 6)]]  # B(sig+1),B(sig),B(sig-1),B(sig-2)
G = {}


def qa(x):
    x = Fr(x)
    return arb(x.numerator) / arb(x.denominator)


def arb_lo_fr(x, k=48):  # rational with denominator 2^k, <= x
    m, e = x.lower().mid().man_exp()
    q = Fr(int(m)) * (Fr(2) ** int(e))
    n = (q * 2 ** k).__floor__()
    return Fr(n, 2 ** k)


def load(path):
    d = json.load(open(path))
    P = dict(alpha=Fr(d['alpha']), R=Fr(d['R']), h=Fr(d['h']), c=Fr(d['c']), bound=Fr(d['bound']))
    a = {}
    for k, v in d['a'].items():
        i, j = (int(z) for z in k.split(','))
        assert i >= j >= 0, k
        a[(i, j)] = Fr(v)
    P['a'] = a
    P['N'] = max(i for i, j in a if a[(i, j)] != 0)
    return P


def setup(P):
    G.clear(); G.update(P)
    al = qa(P['alpha']); G['al'] = al; G['p'] = 3 - al; G['Ra'] = qa(P['R']); G['ha'] = qa(P['h'])
    G['ca'] = qa(P['c'])
    G['kappa'] = -2 / (al * (1 - al) * (2 - al) * (3 - al))
    G['Calpha'] = -8 * (1 - al).gamma() * (2 * al).gamma() * (arb.pi() * al / 2).cos() ** 2 / (1 + al).gamma()
    G['hma'] = G['ha'] ** (-al)


def acoef(i, j):
    i, j = abs(i), abs(j)
    return G['a'].get((max(i, j), min(i, j)), 0)


def pmul(p, q):
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] += x * y
    return r


# ---------------- C3 ----------------
def check_C3():
    a = G['a']; tot = Fr(0)
    for (i, j), v in a.items():
        mult = (1 if i == 0 else 2) * (1 if j == 0 else 2) * (1 if i == j else 2)
        tot += mult * v
    spl = G['h'] ** 2 * tot / 2
    al, R = G['al'], G['Ra']
    rad = G['ca'] * al * R ** (2 - al) / (2 - al)
    half = rad + qa(spl)
    ok = half < qa(G['bound'])
    return dict(half_mass=str(half), spline_part=str(spl), radial_part=str(rad), bound=str(G['bound']),
                bound_minus_half_upper=str((qa(G['bound']) - half).lower()), ok=bool(ok))


# ---------------- C1 / C2: exact Bernstein ----------------
def cell_S(I, J):
    """bicubic S on cell (I,J) as coefficient matrix C[e][f] of sig^e tau^f (exact)."""
    C = [[Fr(0)] * 4 for _ in range(4)]
    for q in range(4):
        for r in range(4):
            av = acoef(I - 1 + q, J - 1 + r)
            if av:
                for e in range(4):
                    for f in range(4):
                        C[e][f] += av * BAS[q][e] * BAS[r][f]
    return C


def psi_minorant(rlo, rhi):
    """rational quadratic q0+q1*(r-r0)+q2*(r-r0)^2 <= Psi(r) on (0,rhi] (r>=rlo), returns (r0,q0,q1,q2)."""
    al, R = G['al'], G['Ra']
    r0 = (rlo + rhi) / 2
    if 2 * rlo < rhi:  # near the singularity: expand at the far radial end (Psi''>=Psi''(rhi) on (0,rhi])
        r0 = rhi
    if r0 >= G['R']:
        return (r0, Fr(0), Fr(0), Fr(0))
    r0a = qa(r0)
    psi0 = r0a ** (-al) - R ** (-al)
    d1 = -al * r0a ** (-al - 1)
    q1 = arb_lo_fr(d1.mid() + 0 * d1)  # rational close to Psi'(r0)
    q1 = Fr(q1)
    err = (d1 - qa(q1)).abs_upper() * qa(max(rhi - r0, r0 - rlo))
    q0 = arb_lo_fr(psi0 - err)
    q2 = Fr(0)
    if rhi < G['R']:
        q2 = arb_lo_fr(al * (al + 1) * qa(rhi) ** (-al - 2) / 2)  # min Psi''/2 on (0,rhi]
        if q2 < 0:
            q2 = Fr(0)
    else:  # straddles R: Psi >= tangent (convex) still; drop curvature
        q2 = Fr(0)
    return (r0, q0, q1, q2)


def comb(n, k):
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def bern_from_power(C, de, df):
    """power coeffs C[e][f] (deg de x df) on [0,1]^2 -> Bernstein coeffs."""
    T = [[Fr(0)] * (df + 1) for _ in range(de + 1)]
    # convert in x
    X = [[Fr(0)] * (df + 1) for _ in range(de + 1)]
    for i in range(de + 1):
        for e in range(i + 1):
            for f in range(df + 1):
                X[i][f] += C[e][f] * Fr(comb(i, e), comb(de, e))
    for i in range(de + 1):
        for j in range(df + 1):
            T[i][j] = sum((X[i][f] * Fr(comb(j, f), comb(df, f)) for f in range(j + 1)), Fr(0))
    return T


def casteljau_split(B, axis):
    """split Bernstein net at 1/2 along axis 0 or 1 -> (lo, hi)."""
    if axis == 1:
        Bt = [list(x) for x in zip(*B)]
        lo, hi = casteljau_split(Bt, 0)
        return [list(x) for x in zip(*lo)], [list(x) for x in zip(*hi)]
    n = len(B) - 1
    cols = len(B[0])
    lo = [[None] * cols for _ in range(n + 1)]; hi = [[None] * cols for _ in range(n + 1)]
    for f in range(cols):
        b = [B[i][f] for i in range(n + 1)]
        L = [b[0]]; H = [b[n]]
        for k in range(1, n + 1):
            b = [(b[i] + b[i + 1]) / 2 for i in range(len(b) - 1)]
            L.append(b[0]); H.append(b[-1])
        for i in range(n + 1):
            lo[i][f] = L[i]; hi[i][f] = H[n - i]
    return lo, hi


def bern_nonneg(B, maxdepth=14):
    """prove all values >= 0 on [0,1]^2 by subdivision; returns (ok, nboxes, depth, witness)."""
    stack = [(B, 0)]; nb = 0; md = 0
    while stack:
        b, d = stack.pop(); nb += 1; md = max(md, d)
        mn = min(min(r) for r in b)
        if mn >= 0:
            continue
        corners = [b[0][0], b[0][-1], b[-1][0], b[-1][-1]]
        if min(corners) < 0:
            return (False, nb, md, 'negative corner value %s' % min(corners))
        if d >= maxdepth:
            return (False, nb, md, 'depth exhausted')
        lo, hi = casteljau_split(b, d % 2)
        stack.append((lo, d + 1)); stack.append((hi, d + 1))
    return (True, nb, md, '')


def kernel_poly(I, J, s0, t0, w, shift, tri):
    """exact lower polynomial for K0 - shift on sub-box [s0,s0+w]x[t0,t0+w] of cell (I,J),
    in local x,y in [0,1]; tri=True maps triangle {x+y<=1}-of-box via Duffy (sig=x, tau=(1-x)y)."""
    C = cell_S(I, J)
    h = G['h']
    # local: sig = (s0-I) + w*x, tau = (t0-J) + w*y  (or Duffy)
    a0, b0 = s0 - I, t0 - J
    if tri:
        X = [[a0, w]]  # sig(x,y) as bivariate dict-poly
    # build bivariate polys as dict {(e,f):coef}
    def padd(A, Bp, k=1):
        R_ = dict(A)
        for key, v in Bp.items():
            R_[key] = R_.get(key, 0) + k * v
        return R_
    def pm(A, Bp):
        R_ = {}
        for (e1, f1), v1 in A.items():
            for (e2, f2), v2 in Bp.items():
                kk = (e1 + e2, f1 + f2); R_[kk] = R_.get(kk, 0) + v1 * v2
        return R_
    sig = {(0, 0): a0, (1, 0): w}
    if tri:
        tau = {(0, 0): b0, (0, 1): w, (1, 1): -w}
    else:
        tau = {(0, 0): b0, (0, 1): w}
    sp = [{(0, 0): Fr(1)}]
    tp = [{(0, 0): Fr(1)}]
    for _ in range(3):
        sp.append(pm(sp[-1], sig)); tp.append(pm(tp[-1], tau))
    P = {}
    for e in range(4):
        for f in range(4):
            if C[e][f]:
                P = padd(P, pm(sp[e], tp[f]), C[e][f])
    # radial minorant: r = h*(I+J+sig+tau)
    rlo = h * (s0 + t0); rhi = h * (s0 + t0 + (w if tri else 2 * w))
    if rlo < G['R']:
        r0, q0, q1, q2 = psi_minorant(rlo, rhi)
        dr = padd(padd({(0, 0): h * (I + J) - r0}, sig, h), tau, h)
        rad = padd(padd({(0, 0): q0}, dr, q1), pm(dr, dr), q2)
        P = padd(P, rad, G['c'])
    P = padd(P, {(0, 0): -shift})
    de = max([e for e, f in P] + [0]); df = max([f for e, f in P] + [0])
    de = max(de, 1); df = max(df, 1)
    Cm = [[P.get((e, f), Fr(0)) for f in range(df + 1)] for e in range(de + 1)]
    return Cm, de, df


def kernel_cell_job(args):
    I, J, kind, maxsub = args
    # kind 'C1': whole cell K0>=0 ; 'C2': K0>=1 on cell (full) ; 'C2tri': lower triangle of cell
    shift = Fr(0) if kind == 'C1' else Fr(1)
    tri = kind == 'C2tri'
    tot = 0; mdep = 0
    # adaptive in sub-boxes (needed for radial curvature); start with whole cell
    stack = [(Fr(I), Fr(J), Fr(1), 0)]
    while stack:
        s0, t0, w, d = stack.pop()
        Cm, de, df = kernel_poly(I, J, s0, t0, w, shift, tri)
        B = bern_from_power(Cm, de, df)
        ok, nb, md, wit = bern_nonneg(B, maxdepth=10)
        tot += nb; mdep = max(mdep, d + md)
        if ok:
            continue
        if wit.startswith('negative corner') and (s0 + t0) * G['h'] >= G['R']:
            return (I, J, kind, False, tot, mdep, 'S polynomial negative (exact): ' + wit)
        if d >= maxsub:
            return (I, J, kind, False, tot, mdep, wit + ' at sub-box (%s,%s,%s)' % (s0, t0, w))
        hw = w / 2
        if tri:  # triangle: lower-left square + two triangles... keep simple: split into 4 triangles via 2 squares+2 tris
            stack.append((s0 + hw, t0, hw, d + 1))  # lower-right triangle
            stack.append((s0, t0 + hw, hw, d + 1))  # upper-left triangle
            # square [s0,s0+hw]x[t0,t0+hw] fully inside the triangle
            ok2, nb2, md2, w2 = sq_adapt(I, J, s0, t0, hw, shift, d + 1, maxsub)
            tot += nb2; mdep = max(mdep, md2)
            if not ok2:
                return (I, J, kind, False, tot, mdep, w2)
        else:
            for ds in (0, hw):
                for dt in (0, hw):
                    stack.append((s0 + ds, t0 + dt, hw, d + 1))
    return (I, J, kind, True, tot, mdep, '')


def sq_adapt(I, J, s0, t0, w, shift, d0, maxsub):
    stack = [(s0, t0, w, d0)]; tot = 0; mdep = 0
    while stack:
        s, t, ww, d = stack.pop()
        Cm, de, df = kernel_poly(I, J, s, t, ww, shift, False)
        ok, nb, md, wit = bern_nonneg(bern_from_power(Cm, de, df), maxdepth=10)
        tot += nb; mdep = max(mdep, d + md)
        if ok:
            continue
        if d >= maxsub:
            return (False, tot, mdep, wit + ' at (%s,%s,%s)' % (s, t, ww))
        hw = ww / 2
        for ds in (0, hw):
            for dt in (0, hw):
                stack.append((s + ds, t + dt, hw, d + 1))
    return (True, tot, mdep, '')


# ---------------- C4: generator ----------------
def I_d(d):  # int_0^inf (R+s)^{-1-a}(d+s)^{-a} ds
    al, R = G['al'], G['Ra']
    return R ** (-2 * al) / (2 * al) * (1 - d / R).hypgeom_2f1(al, 2 * al, 2 * al + 1)


def Ip_d(d):  # I'(d)
    al, R = G['al'], G['Ra']
    return -al * R ** (-1 - 2 * al) / (1 + 2 * al) * (1 - d / R).hypgeom_2f1(1 + al, 1 + 2 * al, 2 + 2 * al)


def Gm(p, q, x, y):  # int_y^R z^-p (x+y-z)^-q dz
    A = x + y; R = G['Ra']; c = 1 - p
    def Phi(t):
        return t ** c / c * t.hypgeom_2f1(c, q, c + 1)
    return A ** (1 - p - q) * (Phi(R / A) - Phi(y / A))


def Gp(p, q, x, y):  # int_y^R z^-p (x-y+z)^-q dz
    B = x - y; R = G['Ra']; c = p + q - 1
    def Phi(t):
        return t ** c / c * (-B * t).hypgeom_2f1(q, c, c + 1)
    return Phi(1 / y) - Phi(1 / R)


def Jfun(x, y, which):
    """J(x,y) (which=0), J_x (1), J_y (2) for x+y>R, 0<y; zero if y>=R."""
    al, R = G['al'], G['Ra']; b = 1 + al
    if not (y < R):
        if y >= R:
            return arb(0)
        raise ValueError('ambiguous y vs R')
    if which == 0:
        return Gm(al, b, x, y) + Gp(al, b, x, y) - R ** (-al) * ((x + y - R) ** (-al) - (x - y + R) ** (-al)) / al
    if which == 1:
        return -b * (Gm(al, b + 1, x, y) + Gp(al, b + 1, x, y)) + R ** (-al) * ((x + y - R) ** (-b) - (x - y + R) ** (-b))
    return -al * (Gm(1 + al, b, x, y) + Gp(1 + al, b, x, y))


def APsi_in(u, v):
    al, R = G['al'], G['Ra']; r = u + v
    return G['Calpha'] * r ** (-2 * al) + 4 * I_d(R - r) + 2 * I_d(R + u - v) + 2 * I_d(R + v - u)


def APsi_out(u, v):
    return 2 * (Jfun(u, v, 0) + Jfun(v, u, 0))


def hull(a, b):
    return a.union(b)


def cell_AS_data(I, J):
    """P_m(tau) coeffs (for |s-m|^p) and Q_n(sig) coeffs (for |t-n|^p) on cell (I,J)."""
    N = G['N'] + 2
    Pm = []
    for m in range(-N, N + 1):
        D = [sum(W5[k + 2] * acoef(m - k, J - 1 + r) for k in range(-2, 3)) for r in range(4)]
        if any(D):
            co = [sum(D[r] * BAS[r][e] for r in range(4)) for e in range(4)]
            Pm.append((m, [qa(x) for x in co]))
    Qn = []
    for n in range(-N, N + 1):
        E = [sum(W5[k + 2] * acoef(I - 1 + q, n - k) for k in range(-2, 3)) for q in range(4)]
        if any(E):
            co = [sum(E[q] * BAS[q][e] for q in range(4)) for e in range(4)]
            Qn.append((n, [qa(x) for x in co]))
    return Pm, Qn


def horner(co, x):
    return ((co[3] * x + co[2]) * x + co[1]) * x + co[0]


def dhorner(co, x):
    return (3 * co[3] * x + 2 * co[2]) * x + co[1]


def powp_pt(x):  # |x|^p at a point (arb exact point)
    if x == 0:
        return arb(0)
    return abs(x) ** G['p']


def powp_iv(x0, x1):  # range of |x|^p for x in [x0,x1] not crossing 0 in interior
    return hull(powp_pt(x0), powp_pt(x1))


def gp_pt(x):  # sgn(x)|x|^{p-1}
    if x == 0:
        return arb(0)
    v = abs(x) ** (G['p'] - 1)
    return v if x > 0 else -v


def AS_eval(data, I, J, s, t):
    Pm, Qn = data
    sig = s - I; tau = t - J
    tot = arb(0)
    for m, co in Pm:
        tot += powp_pt(s - m) * horner(co, tau)
    for n, co in Qn:
        tot += powp_pt(t - n) * horner(co, sig)
    return tot


def AS_grad(data, I, J, s0, s1, t0, t1):
    Pm, Qn = data; p = G['p']
    sigI = hull(s0 - I, s1 - I); tauI = hull(t0 - J, t1 - J)
    gs = arb(0); gt = arb(0)
    for m, co in Pm:
        gs += p * hull(gp_pt(s0 - m), gp_pt(s1 - m)) * horner(co, tauI)
        gt += powp_iv(s0 - m, s1 - m) * dhorner(co, tauI)
    for n, co in Qn:
        gs += powp_iv(t0 - n, t1 - n) * dhorner(co, sigI)
        gt += p * hull(gp_pt(t0 - n), gp_pt(t1 - n)) * horner(co, sigI)
    return gs, gt


def maxabs(x):
    return x.abs_upper()


def c4_box(data, I, J, s0, s1, t0, t1, cache=None):
    """returns certified lower bound (arb) of A K0 on box in (s,t) knot units."""
    h = G['ha']; R = G['Ra']; al = G['al']; c = G['ca']; K = G['kappa'] * G['hma']
    S0, S1, T0, T1 = (qa(x) for x in (s0, s1, t0, t1))
    sc = (S0 + S1) / 2; tc = (T0 + T1) / 2; ws = S1 - S0; wt = T1 - T0
    ASc = K * AS_eval(data, I, J, sc, tc)
    gs, gt = AS_grad(data, I, J, S0, S1, T0, T1)
    gs = K * gs; gt = K * gt
    u0, u1, v0, v1 = h * S0, h * S1, h * T0, h * T1
    rmin, rmax = u0 + v0, u1 + v1
    uc, vc = h * sc, h * tc
    bounds = []
    interior = rmax < R
    exterior = rmin > R
    # mean-value form with radial gradient
    if interior and rmin > 0:
        Pc = APsi_in(uc, vc)
        def rr(x):
            return -2 * al * G['Calpha'] * x ** (-2 * al - 1)
        g_r = hull(rr(rmin), rr(rmax))  # d/dr of C r^-2a
        g_4 = hull(-4 * Ip_d(R - rmin), -4 * Ip_d(R - rmax))  # d/dr 4I(R-r)
        dmin, dmax = u0 - v1, u1 - v0  # u-v range
        Ipp = hull(Ip_d(R + dmin), Ip_d(R + dmax))  # I'(R+u-v)
        Ipm = hull(Ip_d(R - dmax), Ip_d(R - dmin))  # I'(R+v-u)
        gu = g_r + g_4 + 2 * Ipp - 2 * Ipm
        gv = g_r + g_4 - 2 * Ipp + 2 * Ipm
        Gs = gs + c * h * gu; Gt = gt + c * h * gv
        bounds.append(ASc + c * Pc - maxabs(Gs) * ws / 2 - maxabs(Gt) * wt / 2)
    elif exterior and v0 > 0:
        Pc = APsi_out(uc, vc)
        # monotone: J_x, J_y increasing in both args (negative, -> 0)
        jx_uv = hull(Jfun(u0, v0, 1), Jfun(u1, v1, 1)); jy_uv = hull(Jfun(u0, v0, 2), Jfun(u1, v1, 2))
        jx_vu = hull(Jfun(v0, u0, 1), Jfun(v1, u1, 1)); jy_vu = hull(Jfun(v0, u0, 2), Jfun(v1, u1, 2))
        gu = 2 * (jx_uv + jy_vu); gv = 2 * (jy_uv + jx_vu)
        Gs = gs + c * h * gu; Gt = gt + c * h * gv
        bounds.append(ASc + c * Pc - maxabs(Gs) * ws / 2 - maxabs(Gt) * wt / 2)
    if bounds and not (bounds[0] >= 0) and cache is not None:
        # corner form: f >= min(corner values) - (width(f_s) ws + width(f_t) wt)/4  (tensor secant lemma)
        cv = []
        for (ps, pt) in ((s0, t0), (s0, t1), (s1, t0), (s1, t1)):
            if (ps, pt) not in cache:
                cache[(ps, pt)] = point_AK(data, I, J, ps, pt) if (pt > 0 and ps + pt > 0) else None
            cv.append(cache[(ps, pt)])
        if all(x is not None for x in cv):
            mn = cv[0].lower()
            for x in cv[1:]:
                if x.lower() < mn: mn = x.lower()
            bounds.append(mn - (Gs.rad() * ws + Gt.rad() * wt) / 2)
    if not bounds or not (max(b.lower() for b in bounds) >= 0):
        # monotone radial lower bound + mean-value AS
        ASlo = ASc - maxabs(gs) * ws / 2 - maxabs(gt) * wt / 2
        lows = []
        if not (rmin >= R):  # some interior part
            rcap = rmax if rmax < R else R
            dmin, dmax = u0 - v1, u1 - v0
            if rmin < R:
                lows.append(G['Calpha'] * rcap ** (-2 * al) + 4 * I_d(R - rmin) + 2 * I_d(R + dmax) + 2 * I_d(R - dmin))
            else:
                lows.append(None)
        if not (rmax <= R):  # some exterior part
            if u1 + v1 > R and v1 > 0:
                lows.append(APsi_out(u1, v1))
            else:
                lows.append(None)
        if all(x is not None for x in lows) and lows:
            lo = lows[0]
            for x in lows[1:]:
                lo = arb(min(lo.lower(), x.lower()))
            bounds.append(ASlo + c * lo.lower())
    if not bounds:
        return None
    best = bounds[0]
    for b in bounds[1:]:
        if b.lower() > best.lower():
            best = b
    return best
    for b in bounds[1:]:
        if b.lower() > best.lower():
            best = b
    return best


def c4_cell_job(args):
    I, J, maxdepth = args
    data = cell_AS_data(I, J)
    stack = [(Fr(I), Fr(I + 1), Fr(J), Fr(J + 1), 0)]
    nb = 0; md = 0; minlo = None; cache = {}
    while stack:
        s0, s1, t0, t1, d = stack.pop()
        if J == I and t0 > s1:  # strictly above diagonal: covered by symmetry
            continue
        nb += 1; md = max(md, d)
        lb = c4_box(data, I, J, s0, s1, t0, t1, cache)
        if lb is not None and lb >= 0:
            lo = lb.lower()
            if minlo is None or lo < minlo:
                minlo = lo
            continue
        if d >= maxdepth:
            sc = (s0 + s1) / 2; tc = (t0 + t1) / 2
            val = point_AK(data, I, J, sc, tc)
            return (I, J, False, nb, md, None, 'unresolved box s=[%s,%s] t=[%s,%s]; AK0 at centre = %s' % (s0, s1, t0, t1, val))
        sm = (s0 + s1) / 2; tm = (t0 + t1) / 2
        stack += [(s0, sm, t0, tm, d + 1), (sm, s1, t0, tm, d + 1), (s0, sm, tm, t1, d + 1), (sm, s1, tm, t1, d + 1)]
    return (I, J, True, nb, md, str(minlo), '')


def point_AK(data, I, J, s, t):
    h = G['ha']; R = G['Ra']
    S, T = qa(s), qa(t)
    val = G['kappa'] * G['hma'] * AS_eval(data, I, J, S, T)
    u, v = h * S, h * T
    if u + v < R:
        val += G['ca'] * APsi_in(u, v)
    elif u + v > R:
        val += G['ca'] * APsi_out(u, v)
    return val


def kernel_cell_nonzero(I, J):
    if (I + J) * G['h'] < G['R']:
        return True
    return any(acoef(I - 1 + q, J - 1 + r) for q in range(4) for r in range(4))


def init_worker(P):
    flint.ctx.prec = PREC
    setup(P)


def main():
    path = sys.argv[1]
    only = 'C1,C2,C3,C4'; workers = 6; maxdepth = 22
    for k, a in enumerate(sys.argv):
        if a == '--only': only = sys.argv[k + 1]
        if a == '--workers': workers = int(sys.argv[k + 1])
        if a == '--maxdepth': maxdepth = int(sys.argv[k + 1])
    P = load(path); setup(P)
    out = dict(cert=path, params={k: str(P[k]) for k in ('alpha', 'R', 'h', 'c', 'bound')}, N=P['N'])
    ok_all = True
    print('params', out['params'], 'max index', P['N'], flush=True)
    # parameter sanity: 1<alpha<2 (Tomar Sec.3), c>0, R>0, h>0
    pok = Fr(1) < P['alpha'] < Fr(2) and P['c'] > 0 and P['R'] > 0 and P['h'] > 0 and (1 / P['h']).denominator == 1
    out['param_ok'] = pok; ok_all &= pok
    print('param_ok', pok, flush=True)
    L = P['N'] + 2  # S vanishes for s >= N+2
    if 'C3' in only:
        r = check_C3(); out['C3'] = r; ok_all &= r['ok']
        print('C3', r, flush=True)
    pool = Pool(workers, initializer=init_worker, initargs=(P,))
    if 'C1' in only or 'C2' in only:
        jobs = []
        if 'C1' in only:
            jobs += [(I, J, 'C1', 8) for I in range(L) for J in range(I + 1) if kernel_cell_nonzero(I, J)]
        if 'C2' in only:
            m = 1 / P['h']; assert m.denominator == 1; m = int(m)
            jobs += [(I, J, 'C2', 8) for I in range(m) for J in range(I + 1) if I + J <= m - 2]
            jobs += [(I, J, 'C2tri', 8) for I in range(m) for J in range(I + 1) if I + J == m - 1]
        res = list(pool.imap_unordered(kernel_cell_job, jobs, chunksize=2))
        for x in res:
            if not x[3]:
                print('kernel FAIL', x, flush=True)
        for kind in ('C1', 'C2'):
            rs = [x for x in res if x[2].startswith(kind)]
            if not rs: continue
            bad = [x for x in rs if not x[3]]
            out[kind] = dict(cells=len(rs), bernstein_boxes=sum(x[4] for x in rs), max_depth=max(x[5] for x in rs),
                             failures=[list(map(str, x)) for x in bad[:10]], ok=not bad)
            ok_all &= not bad
            print(kind, out[kind], flush=True)
    if 'C4' in only:
        jobs = [(I, J, maxdepth) for I in range(L) for J in range(I + 1) if kernel_cell_nonzero(I, J)]
        res = []
        for k, x in enumerate(pool.imap_unordered(c4_cell_job, jobs, chunksize=1)):
            res.append(x)
            print('C4cell', k, len(jobs), x, flush=True)
        bad = [x for x in res if not x[2]]
        mins = [arb(x[5]) for x in res if x[5] is not None]
        mn = mins[0]
        for z in mins[1:]:
            if z < mn: mn = z
        out['C4'] = dict(cells=len(res), boxes=sum(x[3] for x in res), max_depth=max(x[4] for x in res),
                         min_certified_lower_bound=str(mn), failures=[list(map(str, x)) for x in bad[:10]], ok=not bad)
        ok_all &= not bad
        print('C4', out['C4'], flush=True)
    pool.close(); pool.join()
    out['ACCEPT'] = bool(ok_all)
    print('RESULT', 'ACCEPT' if ok_all else 'REJECT', flush=True)
    return out


if __name__ == '__main__':
    o = main()
    if '--json' in sys.argv:
        json.dump(o, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, default=str)
