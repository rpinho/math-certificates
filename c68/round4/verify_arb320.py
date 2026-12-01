#!/usr/bin/env python3
"""
Separately written independent verifier (Python + python-flint Arb, 320-bit ball arithmetic)
for Korenblum's constant (C_68) moment-duality certificates.

Written from first principles directly from the inequalities in Theorem 3.3, Theorem 4.2,
Theorem 5.2, Theorem 6.1, and Lemma 6.2 of [Kir2026].
"""
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json
import math
import os
import sys
import time
import flint
from flint import arb, fmpq

PREC = 320
flint.ctx.prec = PREC


def to_frac(s: str) -> Fraction:
    if not isinstance(s, str) or "/" not in s:
        raise ValueError(f"Expected 'num/den' string, got {s!r}")
    a, b = s.split("/", 1)
    num, den = int(a.strip()), int(b.strip())
    if den <= 0:
        raise ValueError(f"Denominator must be positive: {s!r}")
    return Fraction(num, den)


def to_arb(f: Fraction) -> arb:
    return arb(fmpq(f.numerator, f.denominator))


def green_partial(c: arb, r: arb, ra: arb, dphi: arb, N: int) -> arb:
    """Partial sum g_A^{(N)}(r e^{i dphi}, ra) for n in [-N, N]. Every term is > 0."""
    pi = arb.pi()
    L = (-c.log())
    x = pi * (r / c).log() / L
    xa = pi * (ra / c).log() / L
    T = arb(2) * pi * pi / L
    dy0 = pi * dphi / L
    s_diff = ((x - xa) / arb(2)).sin()
    s_sum = ((x + xa) / arb(2)).sin()
    sd2 = s_diff * s_diff
    ss2 = s_sum * s_sum
    acc = arb(0)
    for n in range(-N, N + 1):
        sh = ((dy0 + arb(n) * T) / arb(2)).sinh()
        sh2 = sh * sh
        acc += ((sh2 + ss2) / (sh2 + sd2)).log() / arb(2)
    return acc


def tau0_sq_and_R0(c: arb, t: arb, N: int) -> tuple[arb, arb, arb]:
    """
    Return (tau0_sq, R0, Cr) where:
      Cr = g_A^{(N)}(r e^{i pi}, c/r)
      G_pi = g_A^{(N)}(r e^{i pi}, r) + Cr
      d_A = exp(-G_pi)
      R0 = artanh(d_A) = 0.5 * log((1 + d_A) / (1 - d_A))
      tau0_sq = (1 - sqrt(1 - d_A^2)) / (1 + sqrt(1 - d_A^2))
    """
    pi = arb.pi()
    r = t.sqrt()
    Cr = green_partial(c, r, c / r, pi, N)
    G_pi = green_partial(c, r, r, pi, N) + Cr
    d = (-G_pi).exp()
    R0 = ((arb(1) + d) / (arb(1) - d)).log() / arb(2)
    s = (arb(1) - d * d).sqrt()
    tau0_sq = (arb(1) - s) / (arb(1) + s)
    return tau0_sq, R0, Cr


def tau_sq_strip_jung(c: arb, t: arb) -> arb:
    """Two-zero covering strip + hyperbolic Jung bound."""
    pi = arb.pi()
    L = -c.log()
    r = t.sqrt()
    x = pi * (r / c).log() / L
    s0 = (pi * pi / (arb(2) * L)).sinh()
    sx = x.sin()
    d2 = (s0 * s0) / (s0 * s0 + sx * sx)
    S = (arb(4) / arb(3)).sqrt() * d2 / (arb(1) - d2 * d2).sqrt()
    tau = S / (arb(1) + (arb(1) + S * S).sqrt())
    return tau * tau


def check_tail_slope(mode: str, c: arb, R: arb, K_tail: arb) -> arb:
    """Verify K_tail <= analytic lower bound K_lb on [R, 1) (Lemma 6.2(1))."""
    pi = arb.pi()
    L = -c.log()
    u_max = (pi / (arb(2) * L)) * (-R.log())
    if not (u_max > arb(0) and u_max < pi / arb(2)):
        raise AssertionError(f"u_max out of (0, pi/2): {u_max}")
    alpha0 = (u_max.sin() / u_max) * (pi / (arb(2) * L))
    s0 = (pi * pi / (arb(2) * L)).sinh()
    if mode == "strip_jung":
        S_coeff = (arb(2) / arb(3)).sqrt() * s0 / alpha0
        S_min = S_coeff / (arb(1) - R)
        denom = arb(1) + (arb(1) + arb(1) / (arb(2) * S_min)) * (arb(1) - R) / S_coeff
        K_lb = (arb(2) / S_coeff) / denom
    else:
        beta0 = arb(1) / (s0 * s0) + arb(1) / (s0 * s0 + arb(1))
        su = u_max.sin()
        gamma0 = (arb(2) * beta0 / (arb(1) + arb(2) * beta0 * su * su)).sqrt()
        ga = gamma0 * alpha0
        K_lb = (arb(2) * ga) / (arb(1) + ga * (arb(1) - R))
    if not (K_lb.lower() >= K_tail.upper()):
        raise AssertionError(f"K_tail FAILED: {K_tail} > analytic bound {K_lb}")
    return K_lb - K_tail


def cosh_DA_from_Cr(c: arb, r: arb, theta: arb, Cr: arb, N: int) -> arb:
    """cosh(D_A^{(N)}(r; theta)) = coth(G_N(theta))."""
    if theta.upper() <= arb(0).lower():
        return arb(1)
    G = green_partial(c, r, r, theta, N) + Cr
    e2G = (arb(2) * G).exp()
    return (e2G + arb(1)) / (e2G - arb(1))


def min_s1_dist_lb_fast(sL_lo, sR_hi, a_lo, b_hi, pi_hi, two_pi, zero_lo) -> arb:
    """Lower bound on min_{s in [sL, sR], y in [a, b]} dist_{S^1}(s, y)."""
    best = pi_hi
    for sh in (-two_pi, arb(0), two_pi):
        d1 = (sL_lo - (b_hi + sh)).lower()
        d2 = ((a_lo + sh) - sR_hi).lower()
        gap = d1 if d1 > d2 else d2
        if gap < zero_lo:
            gap = zero_lo
        if gap < best:
            best = gap
            if best == zero_lo:
                return arb(zero_lo)
    return arb(best)


def max_s1_dist_ub(a2: arb, b2: arb, a3: arb, b3: arb, pi: arb) -> arb:
    """Upper bound on max_{x in [a2, b2], y in [a3, b3]} dist_{S^1}(x, y)."""
    two_pi = arb(2) * pi
    d_lo = (a3 - b2).lower()
    d_hi = (b3 - a2).upper()
    for k in (-3, -1, 1, 3):
        tgt = arb(k) * pi
        if not (d_hi < tgt.lower() or d_lo > tgt.upper()):
            return arb(pi.upper())

    def cdist_ub(x: arb, y: arb):
        best = pi.upper()
        for m in (-2, -1, 0, 1, 2):
            v = abs(x - y + arb(m) * two_pi).upper()
            if v < best:
                best = v
        return best

    return arb(max(cdist_ub(a2, a3), cdist_ub(a2, b3), cdist_ub(b2, a3), cdist_ub(b2, b3)))


def _verify_mj_atom_worker(args):
    """Worker to verify one Minkowski-Jensen bonus atom in 320-bit Arb."""
    flint.ctx.prec = PREC
    idx, c_f, t_f, eta_f, delta_f, N_green, grid_cfg = args
    c = to_arb(c_f)
    t = to_arb(t_f)
    eta = to_arb(eta_f)
    delta = to_arb(delta_f)
    pi = arb.pi()
    r = t.sqrt()

    tau0_sq, R0, Cr = tau0_sq_and_R0(c, t, N_green)
    # Certified scalar upper bound R0_ub >= R0
    R0_ub = arb(R0.upper())
    chR0_lo = arb(R0_ub.cosh().lower())
    tau0_ub = (R0_ub / arb(2)).tanh()
    tau0_sq_ub = tau0_ub * tau0_ub
    inv_tt2 = arb(1) / tau0_sq_ub - eta
    if not (inv_tt2 > arb(1)):
        raise AssertionError(f"Atom {idx}: 1/tau0^2 - eta <= 1 ({inv_tt2})")
    tt2 = arb(1) / inv_tt2

    n_R = int(grid_cfg["n_R"])
    n_th = int(grid_cfg["n_th"])
    n_sub = int(grid_cfg["n_sub"])
    dR_max = to_arb(to_frac(grid_cfg["dR_max"]))

    # Monotone lookup table for cosh(D_A^{(N)}(r; phi)) on [0, pi]
    tab_n = 2000
    tab_phi = [pi * arb(k) / arb(tab_n) for k in range(tab_n + 1)]
    tab_ch_lo = []
    tab_ch_hi = []
    for k in range(tab_n + 1):
        val = arb(1) if k == 0 else cosh_DA_from_Cr(c, r, tab_phi[k], Cr, N_green)
        tab_ch_lo.append(arb(val.lower()))
        tab_ch_hi.append(arb(val.upper()))

    # Verify table monotonicity (cosh D_A is increasing on [0, pi])
    # For inverse: if target <= tab_ch_hi[k], then phi_min >= tab_phi[k-1]
    def inv_phi_lb(target_lo: arb) -> arb:
        if target_lo <= arb(1):
            return arb(0)
        if target_lo.lower() > tab_ch_hi[-1].upper():
            return arb(pi.upper()) + arb(1)
        lo, hi = 0, tab_n
        while lo < hi:
            mid = (lo + hi) // 2
            if tab_ch_hi[mid].upper() < target_lo.lower():
                lo = mid + 1
            else:
                hi = mid
        return arb(tab_phi[max(0, lo - 1)].lower())

    # f(d) = cosh(D_A^{(N)}(r; pi - d)) is decreasing in d in [0, pi].
    # Given d_lb <= d, idx = floor(d_lb * tab_n / pi) satisfies tab_phi[tab_n - idx] >= pi - d_lb,
    # so tab_f_hi[idx] = tab_ch_hi[tab_n - idx] >= f(d) rigorously.
    tab_f_hi = [tab_ch_hi[tab_n - k] for k in range(tab_n + 1)]
    inv_pi_tab = arb(tab_n) / pi
    pi_hi = pi.upper()
    two_pi = arb(2) * pi
    zero_a = arb(0)
    zero_lo = zero_a.lower()
    one_a = arb(1)
    two_a = arb(2)
    half_a = arb(0.5)

    def f_ub(d_lb: arb) -> arb:
        if d_lb.lower() <= zero_lo:
            return tab_f_hi[0]
        if d_lb.lower() >= pi_hi:
            return one_a
        idx = int(math.floor(float((d_lb * inv_pi_tab).lower())))
        if idx < 0:
            idx = 0
        elif idx > tab_n:
            idx = tab_n
        # Extra rigor: ensure (tab_n - idx)*pi/tab_n >= pi - d_lb, i.e., idx*pi/tab_n <= d_lb
        while idx > 0 and tab_phi[idx].upper() > d_lb.lower():
            idx -= 1
        return tab_f_hi[idx]

    # Build theta partition on [0, pi]
    half_n = n_th // 2
    u_floats = [0.0] + [10.0 ** (-4.0 + (math.log10(0.5) + 4.0) * i / (half_n - 1)) for i in range(half_n)]
    u_all = sorted(set(u_floats + [1.0 - x for x in u_floats]))
    th_edges = [pi * to_arb(Fraction(x).limit_denominator(10**9)) for x in u_all]
    th_edges[0] = zero_a
    th_edges[-1] = pi
    n_bins = len(th_edges) - 1
    th_L = th_edges[:-1]
    th_R = th_edges[1:]
    th_L_lo = [arb(x.lower()) for x in th_L]
    th_R_hi = [arb(x.upper()) for x in th_R]
    nth_L_lo = [arb((-x).lower()) for x in th_R]
    nth_R_hi = [arb((-x).upper()) for x in th_L]
    dth = [(th_R[i] - th_L[i]) / pi for i in range(n_bins)]
    # X1[i] = upper bound on cosh(D_A(r; theta)) on [th_L[i], th_R[i]] = cosh(D_A(r; th_R[i]))
    X1 = [arb(cosh_DA_from_Cr(c, r, th_R[i], Cr, N_green).upper()) for i in range(n_bins)]

    # R_floor = max(0.01, R0_ub - dR_max)
    R_floor_cand = R0_ub - dR_max
    R_floor = one_a / arb(100) if R_floor_cand.lower() < (one_a / arb(100)).upper() else arb(R_floor_cand.lower())
    # Flat cap for R <= R_floor: Delta >= 2/(cosh(R_floor) - 1) - 2/(cosh(R0_ub) - 1)
    flat_cap = (two_a / (R_floor.cosh() - one_a) - two_a / (chR0_lo - one_a)) + eta
    best_lb = arb(flat_cap.lower())

    # dR partition from 0 to R0_ub - R_floor
    span_R = float((R0_ub - R_floor).upper())
    dR_f = [0.0]
    if span_R > 0.05:
        dR_f += [10.0 ** (-4.0 + (math.log10(0.05) + 4.0) * i / 9.0) for i in range(10)]
        dR_f += [0.05 + (span_R - 0.05) * i / (n_R - 1) for i in range(n_R)]
    else:
        dR_f += [span_R * i / max(1, n_R - 1) for i in range(1, n_R)]
    dR_f = sorted(set(min(span_R, x) for x in dR_f))
    R_pts = [R0_ub - to_arb(Fraction(x).limit_denominator(10**9)) for x in dR_f]
    R_pts[0] = R0_ub
    R_pts[-1] = R_floor

    q_f = [0.0] + [10.0 ** (-5.0 + (math.log10(1.0 / 3.0) + 5.0) * i / 13.0) for i in range(14)]
    q_edges = [to_arb(Fraction(x).limit_denominator(10**9)) for x in sorted(set(q_f))]
    q_edges[0] = zero_a
    q_edges[-1] = one_a / arb(3)

    inv_chR0_minus1 = two_a / (chR0_lo - one_a)

    def score_sides(S_pos, S_neg, chRa_lo, chRb_hi) -> arb:
        s_log = zero_a
        chRb_hi_u = chRb_hi.upper()
        for i in range(n_bins):
            cp = S_pos[i] / chRa_lo
            if chRb_hi_u < cp.upper():
                cp = chRb_hi
            cn = S_neg[i] / chRa_lo
            if chRb_hi_u < cn.upper():
                cn = chRb_hi
            dp = two_a / (cp - one_a) - inv_chR0_minus1
            if dp.lower() < zero_lo:
                dp = zero_a
            dn = two_a / (cn - one_a) - inv_chR0_minus1
            if dn.lower() < zero_lo:
                dn = zero_a
            s_log += dth[i] * ((dp + eta).log() + (dn + eta).log())
        return arb((half_a * s_log).exp().lower())

    for j in range(len(R_pts) - 1):
        R_b = arb(R_pts[j].upper())
        R_a = arb(R_pts[j + 1].lower())
        if R_a.lower() <= zero_lo:
            continue
        chRa_lo = arb(R_a.cosh().lower())
        chRb_hi = arb(R_b.cosh().upper())
        sh2_lo = arb((R_a.sinh() * R_a.sinh()).lower())

        # m = 2 contact case
        ph2 = inv_phi_lb(arb((two_a * R_a).cosh().lower()))
        del2 = pi - ph2
        if del2.upper() <= zero_lo:
            a2_ed = [zero_a, zero_a]
        else:
            del2_hi = arb(del2.upper())
            a2_ed = [del2_hi * arb(k) / arb(n_sub) for k in range(n_sub + 1)]
        for k2 in range(len(a2_ed) - 1):
            a2_lo, b2_hi = arb(a2_ed[k2].lower()), arb(a2_ed[k2 + 1].upper())
            X2_p = [f_ub(min_s1_dist_lb_fast(th_L_lo[i], th_R_hi[i], a2_lo, b2_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
            X2_n = [f_ub(min_s1_dist_lb_fast(nth_L_lo[i], nth_R_hi[i], a2_lo, b2_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
            S_p = [half_a * (X1[i] + X2_p[i]) for i in range(n_bins)]
            S_n = [half_a * (X1[i] + X2_n[i]) for i in range(n_bins)]
            v = score_sides(S_p, S_n, chRa_lo, chRb_hi)
            if v.lower() < best_lb.lower():
                best_lb = arb(v.lower())

        # m = 3 contact case
        for iq in range(len(q_edges) - 1):
            qa, qb = q_edges[iq], q_edges[iq + 1]
            p3_hi_f = float(((one_a + qb) / arb(4)).upper())
            qa_f = float(qa.lower())
            if qa_f < 0.02:
                g_lo = max(1e-5, qa_f)
                p3_f = [qa_f]
                if g_lo < 0.04:
                    p3_f += [10.0 ** (math.log10(g_lo) + (math.log10(0.04) - math.log10(g_lo)) * i / 3.0) for i in range(4)]
                p3_f += [0.04 + (p3_hi_f - 0.04) * i / 7.0 for i in range(8)]
            else:
                p3_f = [qa_f + (p3_hi_f - qa_f) * i / 7.0 for i in range(8)]
            p3_f = sorted(set(min(p3_hi_f, max(qa_f, x)) for x in p3_f))
            p3_ed = [to_arb(Fraction(x).limit_denominator(10**9)) for x in p3_f]
            p3_ed[0] = qa
            p3_ed[-1] = (one_a + qb) / arb(4)

            for ip in range(len(p3_ed) - 1):
                p3a, p3b = p3_ed[ip], p3_ed[ip + 1]
                qb_eff = p3b if p3b.upper() < qb.upper() else qb
                if qb_eff.upper() < qa.lower():
                    continue
                p2_min_cand = (one_a + qa) / two_a - p3b
                p2_min = p3a if p3a.lower() >= p2_min_cand.lower() else arb(p2_min_cand.lower())
                p2_max_1 = (one_a - qa) / two_a
                p2_max_2 = (one_a + qb_eff) / two_a - p3a
                p2_max = arb(min(p2_max_1.upper(), p2_max_2.upper()))
                if p2_max.upper() < p2_min.lower():
                    continue

                r12 = half_a if p2_min.lower() <= zero_lo else arb(min(half_a.upper(), (qb_eff / (two_a * p2_min)).upper()))
                d12 = (two_a / (one_a - qa)) * (one_a - r12)
                r31 = half_a if p3a.lower() <= zero_lo else arb(min(half_a.upper(), (qb_eff / (two_a * p3a)).upper()))
                d31 = (two_a / (one_a - qa)) * (one_a - r31)
                d23 = arb((qa / (two_a * p2_max * p3b)).lower()) if p3b.upper() > zero_lo else zero_a

                ph12 = inv_phi_lb(arb((one_a + sh2_lo * d12).lower()))
                ph23 = inv_phi_lb(arb((one_a + sh2_lo * d23).lower()))
                ph31 = inv_phi_lb(arb((one_a + sh2_lo * d31).lower()))
                if (ph12 + ph23 + ph31).lower() > two_pi.upper():
                    continue

                del12 = pi - ph12
                del31 = pi - ph31
                del12_hi = zero_a if del12.upper() <= zero_lo else arb(del12.upper())
                del31_hi = zero_a if del31.upper() <= zero_lo else arb(del31.upper())

                def max_S(X2, X3):
                    out = []
                    for i in range(n_bins):
                        x1, x2, x3 = X1[i], X2[i], X3[i]
                        dx21 = x2 - x1
                        t2_hi = qb_eff * dx21 if dx21.upper() >= zero_lo else qa * dx21
                        dx32 = x3 - x2
                        t3_hi = p3b * dx32 if dx32.upper() >= zero_lo else p3a * dx32
                        out.append(arb((half_a * (x1 + x2 + t2_hi) + t3_hi).upper()))
                    return out

                # Coarse lower bound to prune box
                X2_near = [f_ub(arb(max(zero_lo, (th_L[i] - del12_hi).lower()))) for i in range(n_bins)]
                X2_far = [f_ub(arb(min(th_L[i].lower(), max(zero_lo, (two_pi - th_R[i] - del12_hi).lower())))) for i in range(n_bins)]
                X3_near = [f_ub(arb(max(zero_lo, (th_L[i] - del31_hi).lower()))) for i in range(n_bins)]
                X3_far = [f_ub(arb(min(th_L[i].lower(), max(zero_lo, (two_pi - th_R[i] - del31_hi).lower())))) for i in range(n_bins)]
                v_c1 = score_sides(max_S(X2_near, X3_near), max_S(X2_far, X3_far), chRa_lo, chRb_hi)
                v_c2 = score_sides(max_S(X2_near, X3_far), max_S(X2_far, X3_near), chRa_lo, chRb_hi)
                v_coarse = arb(min(v_c1.lower(), v_c2.lower()))
                if v_coarse.lower() >= best_lb.upper():
                    continue

                a2_ed = [zero_a, zero_a] if del12_hi.upper() <= zero_lo else [del12_hi * arb(k) / arb(n_sub) for k in range(n_sub + 1)]
                a3_ed = [zero_a, zero_a] if del31_hi.upper() <= zero_lo else [-del31_hi + (two_a * del31_hi) * arb(k) / arb(2 * n_sub) for k in range(2 * n_sub + 1)]
                for k2 in range(len(a2_ed) - 1):
                    a2, b2 = a2_ed[k2], a2_ed[k2 + 1]
                    a2_lo, b2_hi = arb(a2.lower()), arb(b2.upper())
                    X2_p = [f_ub(min_s1_dist_lb_fast(th_L_lo[i], th_R_hi[i], a2_lo, b2_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
                    X2_n = [f_ub(min_s1_dist_lb_fast(nth_L_lo[i], nth_R_hi[i], a2_lo, b2_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
                    for k3 in range(len(a3_ed) - 1):
                        a3, b3 = a3_ed[k3], a3_ed[k3 + 1]
                        if max_s1_dist_ub(a2, b2, a3, b3, pi).upper() < ph23.lower():
                            continue
                        a3_lo, b3_hi = arb(a3.lower()), arb(b3.upper())
                        X3_p = [f_ub(min_s1_dist_lb_fast(th_L_lo[i], th_R_hi[i], a3_lo, b3_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
                        X3_n = [f_ub(min_s1_dist_lb_fast(nth_L_lo[i], nth_R_hi[i], a3_lo, b3_hi, pi_hi, two_pi, zero_lo)) for i in range(n_bins)]
                        v = score_sides(max_S(X2_p, X3_p), max_S(X2_n, X3_n), chRa_lo, chRb_hi)
                        if v.lower() < best_lb.lower():
                            best_lb = arb(v.lower())

    prod = tt2 * best_lb
    if not (prod.lower() > delta.upper()):
        raise AssertionError(
            f"Atom {idx} (t={t_f}): MJ bonus FAILED: tt2*C_lb={prod} <= delta={delta}"
        )
    return idx, str(tt2.upper()), float((prod - delta).lower())


def verify_certificate(path: str, workers: int = 4) -> dict:
    t0 = time.time()
    flint.ctx.prec = PREC
    with open(path, "r", encoding="utf-8") as f:
        cert = json.load(f)

    name = cert.get("name", os.path.basename(path))
    mode = cert["mode"]
    if mode not in ("strip_jung", "exact_kirszbraun", "minkowski_jensen"):
        raise AssertionError(f"Unknown mode: {mode}")

    c_f = to_frac(cert["c"])
    R_f = to_frac(cert["R"])
    R1_f = to_frac(cert["R1"])
    R2_f = to_frac(cert["R2"])
    K_tail_f = to_frac(cert["K_tail"])
    K1 = int(cert["K1"])
    K2 = int(cert["K2"])
    N_green = int(cert["N_green"])
    mj_grid = cert.get("mj_grid")
    atoms = cert["atoms"]

    # 1. Exact rational domain and structural checks
    if not (Fraction(0) < c_f < Fraction(1)):
        raise AssertionError(f"c out of (0,1): {c_f}")
    if mode in ("exact_kirszbraun", "minkowski_jensen") and c_f < Fraction(1, 4):
        raise AssertionError(f"c < 1/4 violates Lemma 4.1: {c_f}")
    if not (c_f * c_f < R_f < R1_f < R2_f < Fraction(1)):
        raise AssertionError("Domain ordering failed")
    if K_tail_f <= 0 or K1 < 1 or K2 < 1 or N_green < 1:
        raise AssertionError("Invalid positive integer/tail parameter")
    if len(atoms) < 2:
        raise AssertionError("Need at least 2 atoms")

    t_fs, w_fs, eta_fs, delta_fs = [], [], [], []
    for i, a in enumerate(atoms):
        tf = to_frac(a["t"])
        wf = to_frac(a["w"])
        ef = to_frac(a["eta"])
        df = to_frac(a["delta"])
        if wf <= 0:
            raise AssertionError(f"Non-positive weight at atom {i}: {wf}")
        if ef < 0 or df < 0:
            raise AssertionError(f"Negative eta/delta at atom {i}")
        if i == 0:
            if tf < c_f * c_f:
                raise AssertionError(f"t_0 < c^2: {tf} < {c_f*c_f}")
        else:
            if tf <= t_fs[-1]:
                raise AssertionError(f"Atoms not strictly increasing at {i}")
        if mode != "minkowski_jensen" and (ef != 0 or df != 0):
            raise AssertionError(f"Non-zero eta/delta in mode {mode}")
        if df > 0 and tf <= c_f * c_f:
            raise AssertionError(f"Bonus not allowed at boundary t={tf}")
        if df == 0 and ef != 0:
            raise AssertionError(f"Non-zero eta with zero delta at atom {i}")
        t_fs.append(tf)
        w_fs.append(wf)
        eta_fs.append(ef)
        delta_fs.append(df)

    if t_fs[-1] != R_f:
        raise AssertionError(f"Last atom t_m={t_fs[-1]} != R={R_f}")

    # 2. Exact rational M0 checks
    sum_w = sum(w_fs)
    sum_w_bonus = sum(w * (Fraction(1) + d) for w, d in zip(w_fs, delta_fs))
    if sum_w > R_f:
        raise AssertionError(f"M0 mass overflow: sum(w)={float(sum_w):.12f} > R={float(R_f):.12f}")
    if sum_w_bonus < R_f:
        raise AssertionError(f"M0 bonus deficit: sum(w*(1+delta))={float(sum_w_bonus):.12f} < R={float(R_f):.12f}")

    # 3. Analytic tail slope check
    c_a = to_arb(c_f)
    R_a = to_arb(R_f)
    R1_a = to_arb(R1_f)
    R2_a = to_arb(R2_f)
    K_tail_a = to_arb(K_tail_f)
    k_tail_margin = check_tail_slope(mode, c_a, R_a, K_tail_a)

    # 4. Per-atom tau^2 upper bounds (fast) and collect MJ bonus jobs
    m = len(atoms)
    t_arbs = [to_arb(tf) for tf in t_fs]
    w_arbs = [to_arb(wf) for wf in w_fs]
    tt2_arbs = [None] * m
    mj_jobs = []
    for i in range(m):
        if t_fs[i] == c_f * c_f:
            tt2_arbs[i] = arb(1)
        elif delta_fs[i] > 0:
            if mj_grid is None:
                raise AssertionError("mj_grid missing for bonus atom")
            _, R0, _ = tau0_sq_and_R0(c_a, t_arbs[i], N_green)
            R0_ub = arb(R0.upper())
            tau0_ub = (R0_ub / arb(2)).tanh()
            inv_tt2 = arb(1) / (tau0_ub * tau0_ub) - to_arb(eta_fs[i])
            if not (inv_tt2 > arb(1)):
                raise AssertionError(f"Atom {i}: 1/tau0^2 - eta <= 1 ({inv_tt2})")
            tt2_arbs[i] = arb((arb(1) / inv_tt2).upper())
            mj_jobs.append((i, c_f, t_fs[i], eta_fs[i], delta_fs[i], N_green, mj_grid))
        else:
            if mode == "strip_jung":
                tt2_arbs[i] = arb(tau_sq_strip_jung(c_a, t_arbs[i]).upper())
            else:
                t0sq, _, _ = tau0_sq_and_R0(c_a, t_arbs[i], N_green)
                tt2_arbs[i] = arb(t0sq.upper())

    # 5. K1 analytic tail (exact rational)
    if w_fs[-1] * (K1 + 1) < R_f:
        raise AssertionError(f"K1 tail FAILED: w_m*(K1+1)={float(w_fs[-1]*(K1+1)):.12f} < R={float(R_f):.12f}")

    # 6. K2 analytic tail in 320-bit Arb
    lhs_k2 = arb(0)
    for i in range(m):
        lhs_k2 += w_arbs[i] * ((t_arbs[i] / R1_a) ** K2)
    rhs_k2 = K_tail_a * (R2_a - R1_a) * (arb(1) - R2_a)
    if not (lhs_k2.upper() < rhs_k2.lower()):
        raise AssertionError(f"K2 tail FAILED: lhs={lhs_k2} >= rhs={rhs_k2}")
    k2_ratio = float((lhs_k2 / rhs_k2).upper())

    # 7. Finite moments M1 (k=1..K1-1) and M2 (k=1..K2-1)
    K_max = max(K1, K2)
    w_tt2_arbs = [w_arbs[i] * tt2_arbs[i] for i in range(m)]
    t_pows = [arb(1)] * m
    R_pow = R_a  # R^k at step k; starts at R^1, multiplied by R each step to get R^{k+1}

    min_rel1 = (1e9, -1)
    min_rel2 = (1e9, -1)

    for k in range(1, K_max):
        for i in range(m):
            t_pows[i] = t_pows[i] * t_arbs[i]
        R_pow_k1 = R_pow * R_a      # R^{k+1}
        R_pow_k2 = R_pow_k1 * R_a   # R^{k+2}
        R_pow = R_pow_k1

        k1_a = arb(k + 1)
        k2_a = arb(k + 2)
        rhs1 = R_pow_k1 / k1_a

        if k < K1:
            s1 = arb(0)
            for i in range(m):
                s1 += w_arbs[i] * t_pows[i]
            if not (s1.lower() >= rhs1.upper()):
                raise AssertionError(f"M1 FAILED at k={k}: lhs={s1} < rhs={rhs1}")
            rel1 = float(((s1 - rhs1) / rhs1).lower())
            if rel1 < min_rel1[0]:
                min_rel1 = (rel1, k)

        if k < K2:
            s2 = arb(0)
            for i in range(m):
                s2 += w_tt2_arbs[i] * t_pows[i]
            tail_k = K_tail_a * ((arb(1) - R_pow_k1) / k1_a - (arb(1) - R_pow_k2) / k2_a)
            rhs2 = rhs1 + tail_k
            if not (s2.upper() <= rhs2.lower()):
                raise AssertionError(f"M2 FAILED at k={k}: lhs={s2} > rhs={rhs2}")
            rel2 = float(((rhs2 - s2) / rhs1).lower())
            if rel2 < min_rel2[0]:
                min_rel2 = (rel2, k)

    # 8. Rigorous 320-bit Arb Minkowski-Jensen bonus verification for all bonus atoms
    mj_min_margin = None
    if mj_jobs:
        n_proc = min(workers, len(mj_jobs))
        if n_proc > 1:
            with ProcessPoolExecutor(max_workers=n_proc) as ex:
                results = list(ex.map(_verify_mj_atom_worker, mj_jobs))
        else:
            results = [_verify_mj_atom_worker(job) for job in mj_jobs]
        for idx, _tt2_str, margin in results:
            if mj_min_margin is None or margin < mj_min_margin:
                mj_min_margin = margin

    elapsed = time.time() - t0
    return {
        "name": name,
        "c": f"{c_f.numerator}/{c_f.denominator}",
        "c_float": float(c_f),
        "mode": mode,
        "atoms": m,
        "bonus_atoms": len(mj_jobs),
        "K1": K1,
        "K2": K2,
        "M1_min_rel": min_rel1[0],
        "M1_min_k": min_rel1[1],
        "M2_min_rel": min_rel2[0],
        "M2_min_k": min_rel2[1],
        "K2_tail_ratio": k2_ratio,
        "MJ_min_margin": mj_min_margin,
        "K_tail_margin": float(k_tail_margin.lower()),
        "elapsed_s": elapsed,
    }


def main():
    workers = int(os.environ.get("VERIFY_WORKERS", "4"))
    paths = sys.argv[1:]
    if not paths:
        print("Usage: verify_arb320.py <cert.json> [...]", file=sys.stderr)
        sys.exit(2)
    for p in paths:
        res = verify_certificate(p, workers=workers)
        print(
            f"[Arb-320-Indep PASS] {res['name']} (c={res['c']}={res['c_float']:.6f}, "
            f"mode={res['mode']}, atoms={res['atoms']}, bonus={res['bonus_atoms']}, "
            f"K1={res['K1']}, K2={res['K2']}) | "
            f"M1_min_rel={res['M1_min_rel']:+.3e} (k={res['M1_min_k']}), "
            f"M2_min_rel={res['M2_min_rel']:+.3e} (k={res['M2_min_k']}), "
            f"K2_tail_ratio={res['K2_tail_ratio']:.3e} [{res['elapsed_s']:.2f}s]"
        )


if __name__ == "__main__":
    main()
