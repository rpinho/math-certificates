# Non-rigorous sanity check: closed forms in check_c47u.py vs direct mpmath quadrature of A K0 (definition).
import sys, mpmath as M
from fractions import Fraction as Fr
sys.path.insert(0, '.')
import check_c47u as C
M.mp.dps = 40
P = C.load(sys.argv[1]); C.setup(P)
al = M.mpf(P['alpha'].numerator)/P['alpha'].denominator; R = M.mpf(P['R'].numerator)/P['R'].denominator
h = M.mpf(1)/32; c = M.mpf(P['c'].numerator)/P['c'].denominator
def B(x):
    x = abs(x)
    if x <= 1: return (4-6*x**2+3*x**3)/6
    if x < 2: return (2-x)**3/6
    return M.mpf(0)
def K0(u, v):
    r = abs(u)+abs(v); val = c*(r**(-al)-R**(-al)) if r < R else M.mpf(0)
    s, t = u/h, v/h
    for i in range(int(M.floor(s))-1, int(M.floor(s))+3):
        for j in range(int(M.floor(t))-1, int(M.floor(t))+3):
            a = C.acoef(i, j)
            if a: val += M.mpf(a.numerator)/a.denominator*B(s-i)*B(t-j)
    return val
def AK(u, v):
    k0 = K0(u, v); tot = 0
    for d in (0, 1):
        def f(t):
            if d == 0: return (K0(u+t, v)+K0(u-t, v)-2*k0)*2*t**(-1-al)
            return (K0(u, v+t)+K0(u, v-t)-2*k0)*2*t**(-1-al)
        x = u if d == 0 else v; y = v if d == 0 else u
        bp = set([M.mpf(10)**-10])
        for k in range(-80, 81):
            for sg in (1, -1):
                q = sg*(k*h - x)
                if q > M.mpf(10)**-10: bp.add(q)
        for q in (R-y-x, x+R-y, x-(R-y), x+y-R, x, abs(x-y)):
            if q > M.mpf(10)**-10: bp.add(q)
        bp = sorted(bp); bp.append(M.mpf(8))
        tot += M.quad(f, bp) + M.quad(f, [8, M.inf])
    return tot
for (s, t) in [(Fr(2981,64), Fr(271,64)), (Fr(1579,32), Fr(275,64)), (Fr(9,8), Fr(5,8)), (Fr(1201,32), Fr(1201,64))]:
    data = C.cell_AS_data(int(s), int(t))
    cf = C.point_AK(data, int(s), int(t), s, t)
    q = AK(M.mpf(s.numerator)/s.denominator*h, M.mpf(t.numerator)/t.denominator*h)
    print('s,t=', s, t, 'r=', M.nstr((s+t)*h, 6), 'closed', cf.str(20), 'quad', M.nstr(q, 20))
