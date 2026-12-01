"""Rigorous lower bound for the Minkowski-Jensen infimum C_MJ(c, sqrt(t), eta)
(PROOF.md Theorem 5.2(2)) by adaptive branch-and-bound.

Arithmetic: arb (256 bits) for every transcendental quantity; everything inside the
branch-and-bound is exact integer arithmetic on outward-rounded fixed-point values
(numpy int64 arrays, integer ops only: no floats anywhere).

Units.  The half circle [0, pi] is cut into M fine units u = pi/M.  F_int[k] is an integer
upper bound of 2^SF * F(k u), where F(phi) = cosh D_A^{(N)}(r; phi) is increasing in phi on
[0, pi] (PROOF.md Lemma 3.1(3); for the partial sum see the pairing argument in Lemma 4.1's
proof).  Hence F(phi) <= F_int[k] / 2^SF for all phi <= k u.

Integrand.  For cosh h(theta) <= H:  Delta(theta) + eta >= max(0, 2/(H-1) - 2/(cosh R0' - 1)) + eta,
and G(H) := log(that) is decreasing in H.  H is bounded by min(cosh R, S/cosh R) with
S = sum_i p_i F(dist(theta, theta_i)).  S is mapped to a geometric grid rho^k (rho = 1+2^-RB);
cosh R_a >= rho^jR, so S/cosh R_a <= rho^(k - jR), and Gtab[n] <= 2^SG * G(rho^n).
"""
import sys

import heapq
from fractions import Fraction
import numpy as np
from flint import arb, fmpq, ctx

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from core import A, load_cert, coshD, G_refl, R0_of, fstr, PREC, now_s

ctx.prec = PREC
SF = 21          # fixed-point bits for F and S
SG = 32          # fixed-point bits for G
PB = 16          # weight p scaled by 2^PB
RB = 16          # rho = 1 + 2^-RB


def to_int_floor(x, shift):
    """floor(2^shift * x) as Python int, rigorous (uses the lower endpoint)."""
    y = (x.lower() * arb(2) ** shift).floor()
    return int(y.unique_fmpz())


def to_int_ceil(x, shift):
    y = (x.upper() * arb(2) ** shift).ceil()
    return int(y.unique_fmpz())


class Atom:
    def __init__(self, cert, j, M_bits=16, log=print):
        self.log = log
        a = cert["atoms"][j]
        self.j = j
        self.t, self.eta, self.delta = a["t"], a["eta"], a["delta"]
        c = A(cert["c"])
        N = cert["N"]
        r = A(self.t).sqrt()
        self.M = 1 << M_bits
        M = self.M
        R0 = R0_of(c, r, N)
        self.R0p = R0.upper()                    # exact arb point >= R0^{(N)}(r)
        tau0 = (self.R0p / 2).tanh()
        tau0sq = tau0 * tau0
        inv = 1 / tau0sq - A(self.eta)
        assert inv.lower() > 1, "1/tau0^2 - eta must exceed 1"
        self.tt2 = 1 / inv                      # tilde tau^2 (enclosure)
        self.target = A(self.delta) / self.tt2.lower()   # need C_MJ > target
        self.logT_hi = self.target.log().upper()
        self.K0_hi = (2 / (self.R0p.cosh() - 1)).upper()
        eta = A(self.eta)
        self.eta_a = eta
        t0 = now_s()
        # ---- F table
        Gr = G_refl(c, r, N)
        pi = arb.pi()
        F = np.zeros(M + 1, dtype=np.int64)
        F[0] = 1 << SF
        self.F_lo = [arb(1)]                     # arb lower bounds of F(k u) (for upper bounds)
        for k in range(1, M + 1):
            v = coshD(c, r, pi * k / M, N, Gr)
            F[k] = to_int_ceil(v, SF)
            self.F_lo.append(v.lower())
        self.R0 = R0
        F = np.maximum.accumulate(F)            # running max: still an upper bound
        self.F = F
        self.log(f"atom {j}: F table {M+1} pts in {now_s()-t0}s; F(pi) <= {F[-1] >> SF}")
        # ---- geometric S grid: Sg[k] <= 2^SF rho^k  (exact integer recurrence, rounded down)
        Fmax = int(F[-1])
        sg = []
        x = (1 << SF) << 40
        top = Fmax << 40
        base = 1 << RB
        while True:
            sg.append(x >> 40)
            if (x >> 40) > Fmax + 2:
                break
            x = (x * (base + 1)) // base
        self.Sg = np.array(sg, dtype=np.int64)
        # ---- G table: Gtab[n] <= 2^SG G(rho^n), n = 0..nmax, with G(rho^n) for n>=1
        rho = A(Fraction(base + 1, base))
        self.lnrho = rho.log()
        nmax = int((self.R0p.cosh().log() / self.lnrho).upper().ceil().unique_fmpz()) + 2
        Gt = np.zeros(nmax + 1, dtype=np.int64)
        K0 = self.K0_hi
        logeta = eta.log()
        p = rho
        for n in range(1, nmax + 1):
            d = (2 / (p - 1)).lower() - K0
            if d.upper() <= 0:
                Gt[n:] = to_int_floor(logeta, SG)
                break
            Gt[n] = to_int_floor((d.lower() + eta).log(), SG)
            p = p * rho
        Gt[0] = Gt[1]
        self.Gt = Gt
        self.nmax = nmax
        self.log(f"atom {j}: tables built in {now_s()-t0}s (|Sg|={len(sg)}, nmax={nmax})")
        # ---- R_floor via flat cap: for R <= Rf, Delta >= 2/(cosh Rf - 1) - K0
        T = self.target.upper()
        chmax = 1 + 2 / (T + K0 - eta)                 # cap passes iff cosh R <= chmax
        Rf = chmax.lower().acosh().lower() - A(Fraction(1, 1000))
        Rf = A(Fraction(int((Rf * 2 ** 20).floor().unique_fmpz()), 2 ** 20))
        capval = ((2 / (Rf.cosh().upper() - 1)).lower() - K0 + eta)
        assert capval.lower() > T, "flat-cap floor fails"
        self.Rf = Rf
        self.cap_log_lb = capval.log().lower()
        # R box as Fractions: [Rf, R0p] (R0p dyadic exact)
        self.Rf_q = Fraction(int((Rf * 2 ** 20).unique_fmpz()), 2 ** 20)
        m, e = self.R0p.mid().man_exp()
        self.R0p_q = Fraction(int(m)) * (Fraction(2) ** int(e))
        assert A(self.R0p_q).overlaps(self.R0p) and A(self.R0p_q).is_exact()
        self.Rcache = {}
        self.nevals = 0

    # ---------- R-dependent quantities (cached by exact R endpoints)
    def Rinfo(self, Ra, Rb):
        key = (Ra, Rb)
        v = self.Rcache.get(key)
        if v is not None:
            return v
        Ra_a, Rb_a = A(Ra), A(Rb)
        cha = Ra_a.cosh().lower()
        chb = Rb_a.cosh().upper()
        jR = int((cha.log() / self.lnrho).lower().floor().unique_fmpz())
        ncap = int((chb.log() / self.lnrho).upper().ceil().unique_fmpz())
        sh = Ra_a.sinh().lower()
        sh2 = (sh * sh).lower()
        ch2R = (2 * Ra_a).cosh().lower()
        v = (jR, min(ncap, self.nmax), sh2, to_int_floor(ch2R, SF))
        if len(self.Rcache) > 200000:
            self.Rcache.clear()
        self.Rcache[key] = v
        return v

    def phimin(self, rhs_int):
        """Lower bound (fine units) on phi with F(phi) >= rhs, given rhs >= rhs_int/2^SF."""
        i = int(np.searchsorted(self.F, rhs_int, side="left"))
        if i > self.M:
            return None                 # impossible: F(pi) < rhs
        return max(0, i - 1)

    # ---------- lower bound of (1/2pi) int log(Delta+eta) over a box; returns int sum and nbins
    def evaluate(self, box, s):
        """box: dict with m, Ra, Rb, a2, b2 (and a3, b3, p2l, p2h, p3l, p3h for m=3).
        Returns (status, value) with status 'pruned' or ('lb', sum_int, nbins)."""
        self.nevals += 1
        M = self.M
        m = box["m"]
        jR, ncap, sh2, ch2R_int = self.Rinfo(box["Ra"], box["Rb"])
        a2, b2 = box["a2"], box["b2"]
        if m == 2:
            ph12 = self.phimin(ch2R_int)
            if ph12 is None:
                return None
            b2 = min(b2, M - ph12)
            if b2 < a2:
                return None
            box["b2"] = b2
        else:
            P = 1 << PB
            p2l, p2h, p3l, p3h = box["p2l"], box["p2h"], box["p3l"], box["p3h"]
            # feasibility of weights: p3 <= p2, p2+p3 >= 1/2, 2 p2 + p3 <= 1, p3 > 0
            # clip the box to the weight polygon (only feasible weights matter; integer
            # clips are rounded outward)
            for _ in range(2):
                p3h = min(p3h, p2h, P - 2 * p2l)
                p2h = min(p2h, (P - p3l + 1) // 2)
                p2l = max(p2l, P // 2 - p3h, p3l)
            if p3l > p3h or p2l > p2h or p3h <= 0:
                return None
            box.update(p2l=p2l, p2h=p2h, p3l=p3l, p3h=p3h)
            Pq = Fraction(1, P)
            q2l, q2h, q3l, q3h = p2l * Pq, p2h * Pq, p3l * Pq, p3h * Pq
            p1h = 1 - q2l - q3l
            k12 = (1 - 2 * q3h) / (2 * p1h * q2h) if q2h > 0 else None
            num31 = 1 - 2 * q2h
            k31 = num31 / (2 * q3h * p1h) if num31 > 0 else Fraction(0)
            num23 = 2 * q2l + 2 * q3l - 1
            k23 = num23 / (2 * q2h * q3h) if num23 > 0 else Fraction(0)
            phs = []
            for kk in (k12, k31, k23):
                if kk is None or kk <= 0:
                    phs.append(0)
                    continue
                rhs = 1 + sh2 * A(kk)
                pm = self.phimin(to_int_floor(rhs, SF))
                if pm is None:
                    return None
                phs.append(pm)
            ph12, ph31, ph23 = phs
            if ph12 + ph31 + ph23 > 2 * M:
                return None
            b2 = min(b2, M - ph12)
            a3, b3 = max(box["a3"], -(M - ph31)), min(box["b3"], M - ph31)
            if b2 < a2 or b3 < a3:
                return None
            box.update(b2=b2, a3=a3, b3=b3)
            # max circular distance between alpha2-arc and alpha3-arc must reach ph23
            if ph23 > 0:
                mid = abs((a2 + b2) - (a3 + b3))            # doubled units, circle 4M
                mid = min(mid % (4 * M), 4 * M - mid % (4 * M))
                dmx = min(2 * M, mid + (b2 - a2) + (b3 - a3))
                if dmx < 2 * ph23:
                    return None
        # ---- theta bins (doubled coordinates, circle length 4M)
        nb = (2 * M) // s
        mb = (2 * np.arange(nb, dtype=np.int64) + 1) * s
        L4 = 4 * M

        def fidx(cm, ch):
            d = np.abs(mb - cm) % L4
            d = np.minimum(d, L4 - d)
            d = np.minimum(2 * M, d + s + ch)
            return self.F[(d + 1) // 2]

        F1 = fidx(0, 0)
        F2 = fidx(a2 + b2 + 2 * M, b2 - a2)
        if m == 2:
            S = (F1 + F2 + 1) // 2
        else:
            F3 = fidx(a3 + b3 + 2 * M, b3 - a3)
            d2 = F2 - F1
            d3 = F3 - F1
            w2 = np.where(d2 >= 0, p2h, p2l)
            w3 = np.where(d3 >= 0, p3h, p3l)
            Ss = F1 * P + w2 * d2 + w3 * d3
            S = -((-Ss) // P)
        k = np.searchsorted(self.Sg, S, side="left")
        n = np.clip(k - jR, 1, ncap)
        tot = int(self.Gt[n].sum())
        return (tot, nb)

    def passes(self, tot, nb):
        # tot/(nb 2^SG) > logT  <=>  tot > nb 2^SG logT
        return A(tot) > A(nb) * arb(2) ** SG * self.logT_hi

    def lb_arb(self, tot, nb):
        return A(Fraction(tot, nb << SG))


def split_dims(box, M):
    """Yield (name, child1, child2) for each splittable parameter dimension."""
    out = []
    Ra, Rb = box["Ra"], box["Rb"]
    if Rb - Ra > Fraction(1, 2 ** 34):
        mid = (Ra + Rb) / 2
        out.append(("R", dict(box, Rb=mid), dict(box, Ra=mid)))
    for nm in (("a2", "b2"), ("a3", "b3"), ("p2l", "p2h"), ("p3l", "p3h")):
        lo, hi = nm
        if lo in box and box[hi] - box[lo] >= 2:
            mid = (box[lo] + box[hi]) // 2
            out.append((lo, dict(box, **{hi: mid}), dict(box, **{lo: mid})))
    return out


def bnb(at, m, s0=256, smin=2, max_evals=400000, deadline=None, log=print):
    M = at.M
    root = dict(m=m, Ra=at.Rf_q, Rb=at.R0p_q, a2=0, b2=M, s=s0)
    if m == 3:
        P = 1 << PB
        root.update(a3=-M, b3=M, p2l=0, p2h=P // 2, p3l=0, p3h=P // 3 + 1)
    # each heap item: (lb_value_key, counter, box, (tot, nb))
    heap = []
    cnt = 0
    r = at.evaluate(root, s0)
    if r is None:
        return dict(status="all_pruned", min_lb=None, leaves=0, evals=at.nevals)
    heapq.heappush(heap, (Fraction(r[0], r[1]), cnt, root, r))
    min_leaf = None
    leaves = 0
    t0 = now_s()
    while heap:
        key, _, box, (tot, nb) = heapq.heappop(heap)
        s = box["s"]
        if at.passes(tot, nb):
            # heap pops the smallest lower bound first; passing is monotone in the key,
            # so this box and every remaining box pass.
            leaves += 1 + len(heap)
            min_leaf = key
            break
        if at.nevals > max_evals or (deadline and now_s() > deadline):
            heapq.heappush(heap, (key, cnt, box, (tot, nb)))
            return dict(status="budget", min_lb=None, open=len(heap), worst=heap[0][0],
                        worst_box=heap[0][2], leaves=leaves, evals=at.nevals)
        cands = []
        if s > smin:
            b = dict(box, s=s // 2)
            r1 = at.evaluate(b, s // 2)
            sc = Fraction(r1[0], r1[1]) if r1 else None
            cands.append((sc, [(b, r1)], "theta"))
        for nm, c1, c2 in split_dims(box, M):
            ch = []
            sc = None
            for cb in (c1, c2):
                rr = at.evaluate(cb, s)
                ch.append((cb, rr))
                if rr is not None:
                    v = Fraction(rr[0], rr[1])
                    sc = v if sc is None or v < sc else sc
            cands.append((sc, ch, nm))
        if not cands:
            return dict(status="stuck", worst=key, worst_box=box, leaves=leaves, evals=at.nevals)
        # best candidate: largest worst-child score (None == all children pruned == +inf)
        def relw(c):
            nm = c[2]
            if nm == "theta":
                return Fraction(0)
            if nm == "R":
                return (box["Rb"] - box["Ra"]) / (at.R0p_q - at.Rf_q)
            hi = {"a2": "b2", "a3": "b3", "p2l": "p2h", "p3l": "p3h"}[nm]
            full = {"a2": M, "a3": 2 * M, "p2l": (1 << PB) // 2, "p3l": (1 << PB) // 3}[nm]
            return Fraction(box[hi] - box[nm], full)
        best = max(cands, key=lambda c: (c[0] is None,
                                         (c[0] if c[0] is not None else 0) > key, relw(c)))
        for cb, rr in best[1]:
            if rr is None:
                continue
            cnt += 1
            heapq.heappush(heap, (Fraction(rr[0], rr[1]), cnt, cb, rr))
        if cnt % 2000 == 0:
            log(f"  atom {at.j} m={m}: evals={at.nevals} open={len(heap)} leaves={leaves} "
                f"worst={fstr(at.lb_arb(heap[0][3][0], heap[0][3][1]) if heap else arb(0), 8)} "
                f"logT={fstr(at.logT_hi, 8)} t={now_s()-t0}s")
    return dict(status="certified" if leaves else "all_pruned", min_lb=min_leaf,
                leaves=leaves, evals=at.nevals)


def run_atom(cert_path, j, M_bits=16, max_evals=400000, hours=None, log=print):
    cert = load_cert(cert_path)
    at = Atom(cert, j, M_bits=M_bits, log=log)
    deadline = now_s() + hours * 3600 if hours else None
    res = {}
    for m in (2, 3):
        res[m] = bnb(at, m, max_evals=max_evals, deadline=deadline, log=log)
        log(f"atom {j} m={m}: {res[m]['status']} leaves={res[m].get('leaves')} evals={res[m].get('evals')}")
    return at, res
