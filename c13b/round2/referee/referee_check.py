#!/usr/bin/env python3
"""
Clean-room referee checker for the C13b lower-bound certificate (Kirschenman binary format,
generalised to any list of odd Reuleaux bodies in the header).  Written from PROOF.md
(sections 1-5) and the referee's own derivation in REFEREE.md section (a).

Arithmetic: exact rationals (fractions.Fraction) for all box geometry, weights, tau, domain,
volume bookkeeping; python-flint arb balls at PREC >= 128 bits for everything involving pi,
cos, sin, sqrt.  No floating-point numbers are created anywhere (weights are decoded from
their IEEE-754 bit patterns into exact dyadic rationals; timing uses integer nanoseconds).

usage: referee_check.py HEADER.json CERT.bin [--procs N] [--tau P/Q] [--bodies 3,5,7,11]
                        [--stop-on-fail] [--limit NLEAVES]
Exit 0 iff every check passed.
"""
import sys, json, mmap, os, time
from fractions import Fraction
from multiprocessing import Pool
from collections import Counter
from flint import arb, fmpq, ctx

PREC = 128
ctx.prec = PREC
MAGIC = b'C13BCERT'


def A(fr):                      # exact rational -> exact arb (dyadic or rounded ball)
    fr = Fraction(fr)
    return arb(fmpq(fr.numerator, fr.denominator))


def dyadic_of_bits(raw8):
    """IEEE-754 binary64 little-endian bytes -> exact Fraction; None for inf/nan."""
    u = int.from_bytes(raw8, 'little')
    s, e, f = u >> 63, (u >> 52) & 0x7ff, u & ((1 << 52) - 1)
    if e == 0x7ff:
        return None
    v = Fraction(f, 1 << 1074) if e == 0 else Fraction((1 << 52) + f) * (Fraction(2) ** (e - 1075))
    return -v if s else v


# ------------------------------------------------------------------------------------ setup
S = {}


def setup(hdr):
    ctx.prec = PREC
    bodies = list(hdr['bodies'])
    S['bodies'] = bodies
    S['KG'] = int(hdr['KG']); S['MD'] = int(hdr['MD'])
    S['tau'] = Fraction(hdr['tau']); S['tauA'] = A(S['tau'])
    S['T'] = Fraction(hdr['texcl'])
    S['dom'] = [(Fraction(a), Fraction(b)) for a, b in hdr['domain']]
    par = []; np_ = 0
    for b in range(len(bodies)):
        if b == 0:
            par.append((np_, np_ + 1, None)); np_ += 2
        else:
            par.append((np_, np_ + 1, np_ + 2)); np_ += 3
    S['par'] = par; S['NP'] = np_
    pi = arb.pi(); S['pi'] = pi
    KG = S['KG']
    pts = []          # global point id -> (body index, qx, qy, |q|)
    S['arcinfo'] = []
    for b, n in enumerate(bodies):
        rho = 1 / (2 * (pi / (2 * n)).cos())
        V = [(rho * (2 * pi * k / n).cos(), rho * (2 * pi * k / n).sin()) for k in range(n)]
        for i in range(n * KG):
            if i < n:
                qx, qy = V[i]; j = None
            else:
                j = (i - n) // (KG - 1); g = (i - n) % (KG - 1) + 1
                beta = 2 * pi * j / n + pi - pi / (2 * n) + g * pi / (n * KG)
                qx = V[j][0] + beta.cos(); qy = V[j][1] + beta.sin()
            pts.append((b, qx, qy, (qx * qx + qy * qy).sqrt()))
            S['arcinfo'].append((b, j, V))
    S['pts'] = pts
    S['disc'] = {}
    S['runstep'] = (2 * pi / S['MD']).sin() / 8


def discpt(a):
    p = S['disc'].get(a)
    if p is None:
        t = 2 * S['pi'] * a / S['MD']
        p = (t.cos() / 2, t.sin() / 2)
        S['disc'][a] = p
    return p


# ------------------------------------------------------------------------- global lemmas
def global_checks(log):
    ok = True
    bodies = S['bodies']; T = S['T']; pi = S['pi']
    if len(set(bodies)) != len(bodies) or any(n < 3 or n % 2 == 0 for n in bodies):
        log('FAIL bodies must be distinct odd >= 3'); ok = False
    if S['KG'] < 2 or S['MD'] < 8:
        log('FAIL KG/MD'); ok = False
    # (1) grid membership: arc point q on arc centred at V_j satisfies |q - V_k|^2 < 1 for k != j.
    #     Corners V_i lie in B_n by Lemma 1.1 (proved in REFEREE.md, exact).
    cnt = Counter()
    for pid, (b, qx, qy, qn) in enumerate(S['pts']):
        _, j, V = S['arcinfo'][pid]
        if j is None:
            continue
        for k, (vx, vy) in enumerate(V):
            if k == j:
                continue
            d2 = (qx - vx) ** 2 + (qy - vy) ** 2
            if not (d2 < 1):
                log('FAIL membership body %d point %d vertex %d' % (bodies[b], pid, k)); ok = False
        cnt[bodies[b]] += 1
    log('  arc grid points proved inside B_n: ' + ', '.join('B%d:%d' % (n, cnt[n]) for n in bodies))
    # (2) domain: exact equality with the reduced box; rotation range >= 2 pi / n
    dom = S['dom']
    if len(dom) != S['NP']:
        log('FAIL domain dimension %d != %d' % (len(dom), S['NP'])); ok = False
        return ok
    for b, n in enumerate(bodies):
        kx, ky, kp = S['par'][b]
        if dom[kx] != (-T, T):
            log('FAIL domain x body %d' % n); ok = False
        if dom[ky] != ((Fraction(0) if b == 0 else -T), T):
            log('FAIL domain y body %d' % n); ok = False
        if kp is not None:
            lo, hi = dom[kp]
            # exact: pi < 22/7 (Archimedes), so hi >= 2*(22/7)/n implies hi > 2 pi / n
            exact = (lo == 0 and hi >= Fraction(44, 7 * n))
            ball = (lo == 0 and A(hi) > 2 * pi / n)
            log('  rotation range body B%d: [0, %s]; hi - 44/(7n) = %s (exact, >=0 needed); arb hi > 2pi/n: %s'
                % (n, hi, hi - Fraction(44, 7 * n), ball))
            if not (exact and ball):
                log('FAIL rotation range body %d' % n); ok = False
    # (3) translation cut-off (Lemma 2.2): f(d_n(T)) > tau for each body
    TA = A(T)
    for n in bodies:
        rho = 1 / (2 * (pi / (2 * n)).cos())
        d = (TA * TA + rho * rho + 2 * rho * TA * (pi / n).cos()).sqrt()
        if not (2 * d >= 1):
            log('FAIL d < 1/2'); ok = False; continue
        f = (pi - (1 / (2 * d)).acos()) / 4 + (d * d - arb(1) / 4).sqrt() / 2
        good = f > S['tauA']
        log('  cut-off lemma B%d: f(d_n(T)) = %s  > tau: %s' % (n, f.str(12), good))
        ok = ok and good
    return ok


# ------------------------------------------------------------------------------ tree walk
def skip_payload(buf, pos):
    nw = buf[pos]; pos += 1
    for _ in range(nw):
        pos += 8
        n = buf[pos] | (buf[pos + 1] << 8); pos += 2
        for _ in range(n):
            pos += 8 if (buf[pos + 3] & 0x80) else 4
    return pos


def walk(buf, NP, chunk=500, sink=None):
    """Preorder walk.  Box of a node = list of (index, level) per dim.  Yields chunks of leaves
    (kind, payload_pos, flat box).  Raises ValueError on malformed tree; records stats in sink."""
    if bytes(buf[:8]) != MAGIC:
        raise ValueError('bad magic')
    L = len(buf); pos = 8
    stack = [(0,) * (2 * NP)]
    nodes = leaves = 0; maxdepth = 0; vol = 0; VOLBITS = 256; out = []
    maxlev = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if pos >= L:
            raise ValueError('truncated: node %d has no byte' % nodes)
        t = buf[pos]; pos += 1
        if t < NP:
            i, l = bx[2 * t], bx[2 * t + 1]
            lo = bx[:2 * t] + (2 * i, l + 1) + bx[2 * t + 2:]
            hi = bx[:2 * t] + (2 * i + 1, l + 1) + bx[2 * t + 2:]
            stack.append(hi); stack.append(lo)
        elif t == 254 or t == 255:
            leaves += 1
            depth = sum(bx[1::2]); maxdepth = max(maxdepth, depth); maxlev = max(maxlev, max(bx[1::2]))
            vol += 1 << (VOLBITS - depth)            # exact volume fraction 2^-depth
            out.append((t, pos, bx))
            if t == 255:
                if pos >= L:
                    raise ValueError('truncated payload')
                pos = skip_payload(buf, pos)
                if pos > L:
                    raise ValueError('truncated payload')
            if len(out) >= chunk:
                yield out; out = []
        else:
            raise ValueError('bad node byte %d at offset %d' % (t, pos - 1))
    if out:
        yield out
    if pos != L:
        raise ValueError('%d trailing bytes after the tree' % (L - pos))
    if sink is not None:
        sink.update(nodes=nodes, leaves=leaves, maxdepth=maxdepth, maxlevel=maxlev,
                    volume_exact_one=(vol == (1 << VOLBITS)))


def box(bx):
    cs = []; hs = []
    for k in range(S['NP']):
        i, l = bx[2 * k], bx[2 * k + 1]
        lo, hi = S['dom'][k]
        w = (hi - lo) / (1 << l)
        cs.append(lo + w * i + w / 2); hs.append(w / 2)
    return cs, hs


# ------------------------------------------------------------------------------ leaf bound
def parse(buf, pos):
    nw = buf[pos]; pos += 1
    W = []
    for _ in range(nw):
        lam = dyadic_of_bits(bytes(buf[pos:pos + 8])); pos += 8
        n = buf[pos] | (buf[pos + 1] << 8); pos += 2
        items = []
        for _ in range(n):
            v = int.from_bytes(buf[pos:pos + 4], 'little', signed=True); pos += 4
            if v >= 0:
                items.append((v,))
            else:
                m = int.from_bytes(buf[pos:pos + 4], 'little', signed=True); pos += 4
                items.append((-1 - v, m))
        W.append((lam, items))
    return W


def cross_ball(ux, uy, un, ur, vx, vy, vn, vr):
    """{u' x v' : |u'-u|<=ur, |v'-v|<=vr} lies within rad of u x v  (eq. 4.2)."""
    return ux * vy - uy * vx, un * vr + vn * ur + ur * vr


def leaf_bound(buf, pos, bx):
    """Returns (ok, reason, L, bodyset_union, nwit)."""
    NP = S['NP']; par = S['par']; pts = S['pts']; MD = S['MD']
    cs, hs = box(bx)
    hA = [A(h) for h in hs]
    bod = []
    for b in range(len(S['bodies'])):
        kx, ky, kp = par[b]
        tx, ty = A(cs[kx]), A(cs[ky])
        hxy = (hA[kx] * hA[kx] + hA[ky] * hA[ky]).sqrt()
        if kp is None:
            co, si, hp = arb(1), arb(0), arb(0)
        else:
            ph = A(cs[kp]); co, si, hp = ph.cos(), ph.sin(), hA[kp]
        bod.append((tx, ty, co, si, hxy, hp))
    W = parse(buf, pos)
    if not W:
        return False, 'no witness', None, None, 0
    lamsum = Fraction(0)
    F = arb(0); g = [arb(0)] * NP; Hc = {}; Hr = {}
    used = set()
    for lam, items in W:
        if lam is None or lam < 0:
            return False, 'bad weight', None, None, 0
        lamsum += lam
        r = witness(items, bod, used)
        if isinstance(r, str):
            return False, r, None, None, 0
        Fw, gw, Hcw, Hrw = r
        la = A(lam)
        F += la * Fw
        for k, v in gw.items():
            g[k] += la * v
        for kl, v in Hcw.items():
            Hc[kl] = Hc.get(kl, arb(0)) + la * v
            Hr[kl] = Hr.get(kl, arb(0)) + la * Hrw[kl]
    if lamsum > 1:
        return False, 'weights sum > 1', None, None, 0
    # Lemma 4.1
    L = F
    for k in range(NP):
        G = abs(g[k]); h = hA[k]
        a = (Hc.get((k, k), arb(0)) - Hr.get((k, k), arb(0))) / 2
        if a > 0:
            # true min over |d|<=h of G d + a d^2 is -G h + a h^2 when G >= 2 a h, else -G^2/(4a);
            # -G^2/(4a) is a valid lower bound whenever a > 0
            mu = (-G * h + a * h * h) if (G >= 2 * a * h) else (-G * G / (4 * a))
        else:
            al = a.lower()                       # exact number <= a
            mu = (-G * h + al * h * h) if (al < 0) else (-G * h)
        L += mu
    for (k, l), c in Hc.items():
        if k < l:
            L -= (abs(c) + Hr[(k, l)]) * hA[k] * hA[l]
    if L > S['tauA']:
        return True, None, L, frozenset(used), len(W)
    return False, 'bound %s not > tau' % L.str(12), L, frozenset(used), len(W)


def witness(items, bod, used):
    par = S['par']; pts = S['pts']; MD = S['MD']; npts = len(pts)
    V = []     # vertex: (body or -1, X, Y, |X|, rX, qx, qy, derivs[(k, dx, dy, dn, dr)], dd or None)
    brk = []   # True if the edge leaving this vertex is a run edge (skip)
    runs = 0
    for it in items:
        if len(it) == 1:
            p = it[0]
            if not (0 <= p < npts):
                return 'point index out of range'
            b, qx, qy, qn = pts[p]
            tx, ty, co, si, hxy, hp = bod[b]
            rx = co * qx - si * qy; ry = si * qx + co * qy
            X, Y = tx + rx, ty + ry
            kx, ky, kp = par[b]
            der = [(kx, arb(1), arb(0), arb(1), arb(0)), (ky, arb(0), arb(1), arb(1), arb(0))]
            dd = None
            if kp is not None:
                der.append((kp, -ry, rx, qn, qn * hp))          # d/dphi R q = J R q
                dd = (kp, -rx, -ry, qn, qn * hp)                 # d2/dphi2 R q = -R q
            V.append((b, X, Y, (X * X + Y * Y).sqrt(), hxy + qn * hp, qx, qy, der, dd))
            brk.append(False)
            used.add(S['bodies'][b])
        else:
            a, m = it
            if not (0 <= a < MD and 0 <= m < MD):
                return 'run index out of range'
            P = discpt(a); Q = discpt((a + m) % MD)
            V.append((-1, P[0], P[1], arb(1) / 2, arb(0), None, None, [], None)); brk.append(True)
            V.append((-1, Q[0], Q[1], arb(1) / 2, arb(0), None, None, [], None)); brk.append(False)
            runs += m
            used.add('D')
    nv = len(V)
    if nv < 3:
        return 'fewer than 3 vertices'
    F = arb(0); g = {}; Hc = {}; Hr = {}
    ssum = arb(0); nobt = 0

    def H(k, l, c, r):
        key = (k, l) if k <= l else (l, k)
        Hc[key] = Hc.get(key, arb(0)) + c
        Hr[key] = Hr.get(key, arb(0)) + r

    def G(k, v):
        g[k] = g.get(k, arb(0)) + v

    for i in range(nv):
        if brk[i]:
            continue
        u = V[i]; v = V[(i + 1) % nv]
        cr = u[1] * v[2] - u[2] * v[1]
        dt = u[1] * v[1] + u[2] * v[2]
        if not (cr > 0):
            return 'centre cross product not > 0'
        if dt > 0:
            ssum += cr / (u[3] * v[3])
        else:
            nobt += 1
        if u[0] >= 0 and u[0] == v[0]:
            # same body: X x Y = a x b + t x R w, w = b - a
            b = u[0]; tx, ty, co, si, hxy, hp = bod[b]; kx, ky, kp = par[b]
            wx = v[5] - u[5]; wy = v[6] - u[6]; wn = (wx * wx + wy * wy).sqrt()
            Rx = co * wx - si * wy; Ry = si * wx + co * wy
            axb = u[5] * v[6] - u[6] * v[5]
            c1, r1 = cross_ball(tx, ty, (tx * tx + ty * ty).sqrt(), hxy, Rx, Ry, wn, wn * hp)
            if not (axb + c1 - r1 > 0):
                return 'same-body cross product not positive on box'
            F += (axb + tx * Ry - ty * Rx) / 2
            G(kx, Ry / 2); G(ky, -Rx / 2)
            if kp is not None:
                G(kp, (tx * Rx + ty * Ry) / 2)                   # t x J R w = t . R w
                H(kx, kp, Rx / 2, wn * hp / 2)
                H(ky, kp, Ry / 2, wn * hp / 2)
                H(kp, kp, -c1 / 2, r1 / 2)
        else:
            F += cr / 2
            c1, r1 = cross_ball(u[1], u[2], u[3], u[4], v[1], v[2], v[3], v[4])
            if not (c1 - r1 > 0):
                return 'cross product not positive on box'
            for (k, dx, dy, dn, dr) in u[7]:
                G(k, (dx * v[2] - dy * v[1]) / 2)
            for (k, dx, dy, dn, dr) in v[7]:
                G(k, (u[1] * dy - u[2] * dx) / 2)
            if u[8] is not None:
                k, ex, ey, en, er = u[8]
                c2, r2 = cross_ball(ex, ey, en, er, v[1], v[2], v[3], v[4]); H(k, k, c2 / 2, r2 / 2)
            if v[8] is not None:
                k, ex, ey, en, er = v[8]
                c2, r2 = cross_ball(u[1], u[2], u[3], u[4], ex, ey, en, er); H(k, k, c2 / 2, r2 / 2)
            for (k, dx, dy, dn, dr) in u[7]:
                for (l, ex, ey, en, er) in v[7]:
                    c2, r2 = cross_ball(dx, dy, dn, dr, ex, ey, en, er); H(k, l, c2 / 2, r2 / 2)
    F += S['runstep'] * runs
    tot = ssum / 4 + A(Fraction(nobt, 2)) + A(Fraction(runs, MD))
    if not (tot < 2):
        return 'angle test failed'
    return F, g, Hc, Hr


# --------------------------------------------------------------------------------- driver
WB = None


def winit(hdr, path):
    global WB
    setup(hdr)
    f = open(path, 'rb'); WB = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)


def excluded_ok(bx):
    cs, hs = box(bx); T = S['T']
    for b in range(len(S['bodies'])):
        kx, ky, _ = S['par'][b]
        mx = max(Fraction(0), abs(cs[kx]) - hs[kx]); my = max(Fraction(0), abs(cs[ky]) - hs[ky])
        if mx * mx + my * my >= T * T:
            return True
    return False


def work(chunk):
    n = 0; fails = []; minlo = None; minbox = None; sets = Counter(); nw = Counter()
    for kind, pos, bx in chunk:
        n += 1
        if kind == 254:
            if not excluded_ok(bx):
                fails.append(('excluded leaf not excluded', pos, bx))
            sets['excluded'] += 1
            continue
        ok, why, L, used, k = leaf_bound(WB, pos, bx)
        if not ok:
            fails.append((why, pos, bx))
            continue
        sets['+'.join(sorted(str(x) for x in used))] += 1; nw[k] += 1
        m, e = L.lower().man_exp()
        lo = Fraction(int(m)) * Fraction(2) ** int(e)
        if minlo is None or lo < minlo:
            minlo = lo; minbox = (pos, bx)
    return n, fails, minlo, minbox, sets, nw


def main():
    args = sys.argv[1:]
    def opt(name, default=None, flag=False):
        if name in args:
            i = args.index(name)
            if flag:
                del args[i]; return True
            v = args[i + 1]; del args[i:i + 2]; return v
        return default
    procs = int(opt('--procs', '6')); tau = opt('--tau'); bodies = opt('--bodies')
    stop = opt('--stop-on-fail', flag=True); limit = opt('--limit')
    hdr = json.load(open(args[0])); path = args[1]
    if tau:
        hdr['tau'] = tau
    if bodies:
        hdr['bodies'] = [int(x) for x in bodies.split(',')]
    t0 = time.monotonic_ns()
    setup(hdr)
    log = lambda s: print(s, flush=True)
    log('referee checker (arb %d bits + exact rationals): bodies %s, NP %d, tau %s, T %s'
        % (PREC, S['bodies'], S['NP'], S['tau'], S['T']))
    gok = global_checks(log)
    if not gok and not opt('--full', flag=True):
        print('REFEREE CHECK RESULT: FAIL (global lemma/domain check failed)'); sys.exit(1)
    f = open(path, 'rb'); buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    stats = {}; tot = 0; fails = []; minlo = None; minbox = None; sets = Counter(); nw = Counter()
    lim = int(limit) if limit else None

    def gen():
        sent = 0
        for ch in walk(buf, S['NP'], sink=stats):
            if lim is not None and sent >= lim:
                continue                       # keep walking for the structural check
            sent += len(ch); yield ch
    try:
        with Pool(procs, initializer=winit, initargs=(hdr, path)) as P:
            k = 0
            for n, fl, mlo, mbox, st, w in P.imap_unordered(work, gen(), 4):
                tot += n; fails += fl; sets.update(st); nw.update(w); k += 1
                if mlo is not None and (minlo is None or mlo < minlo):
                    minlo, minbox = mlo, mbox
                if k % 400 == 0:
                    log('  ... %d leaves checked, failures %d, %d s' % (tot, len(fails), (time.monotonic_ns() - t0) // 10 ** 9))
                if stop and fails:
                    log('  stopping at first failure'); P.terminate(); break
    except ValueError as e:
        log('REJECT: malformed tree: %s' % e)
        print('REFEREE CHECK RESULT: FAIL'); sys.exit(1)
    log('  tree: %s' % stats)
    log('  leaves checked %d, failures %d' % (tot, len(fails)))
    for fl in fails[:10]:
        log('  failure: %s at payload offset %d box %s' % fl)
    if minlo is not None:
        log('  min certified leaf lower bound: %s (exact dyadic %s)  at payload offset %d'
            % (arb(fmpq(minlo.numerator, minlo.denominator)).str(16), minlo, minbox[0]))
        log('  margin over tau: %s' % arb(fmpq((minlo - S['tau']).numerator, (minlo - S['tau']).denominator)).str(6))
    log('  body sets used per leaf (union over its witnesses): %s' % dict(sets))
    log('  witnesses per leaf: %s' % dict(sorted(nw.items())))
    full = (lim is None and stats.get('leaves') == tot and stats.get('volume_exact_one'))
    good = gok and not fails and full
    log('elapsed %d s' % ((time.monotonic_ns() - t0) // 10 ** 9))
    print('REFEREE CHECK RESULT: %s' % ('PASS' if good else ('FAIL' if (fails or not gok) else 'INCOMPLETE')))
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
