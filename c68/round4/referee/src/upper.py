"""Upper bound on C_MJ from explicit admissible configurations (m=2, contacts at 0 and pi,
alpha2 = 0, radius R <= R0^{(N)}(r)): the Theorem 5.2(2) expression evaluated with
outward rounding in the other direction.  Used for the negative control and for a two-sided
enclosure of C_MJ."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from fractions import Fraction
from flint import arb
from mj import Atom, A, fstr


def J_upper(at, R):
    """Upper bound of (1/2pi) int log(Delta_bound + eta) for the m=2 antipodal config of radius R."""
    M = at.M
    Ra = A(R)
    assert (2 * Ra).cosh().upper() <= at.F_lo[M] or Ra.upper() <= at.R0.lower()   # admissible
    chlo, chhi = Ra.cosh().lower(), Ra.cosh().upper()
    K0lo = (2 / (at.R0p.cosh() - 1)).lower()
    eta = at.eta_a
    acc = arb(0)
    for k in range(M):          # bin [k u, (k+1) u] of [0, pi]; integrand symmetric in theta
        S = (at.F_lo[k] + at.F_lo[M - k - 1]) / 2     # F(theta) >= F_lo[k], F(pi-theta) >= F_lo[M-k-1]
        H = S.lower() / chhi
        if H.lower() > chlo:
            H = chlo
        H = H.lower()
        d = (2 / (H - 1)).upper() - K0lo
        if d.lower() < 0:
            d = arb(0)
        acc += (d.upper() + eta).log()
    return (acc / M).upper()


def best_upper(at, npts=60):
    """Scan R in [R_floor, R0] and return (min J_upper, R)."""
    lo, hi = at.Rf_q, Fraction(int((at.R0.lower() * 2 ** 30).floor().unique_fmpz()), 2 ** 30)
    best = None
    for i in range(npts + 1):
        R = lo + (hi - lo) * i / npts
        v = J_upper(at, R)
        if best is None or v < best[0]:
            best = (v, R)
    # refine around the best grid point
    step = (hi - lo) / npts
    for i in range(-10, 11):
        R = best[1] + step * i / 10
        if lo <= R <= hi:
            v = J_upper(at, R)
            if v < best[0]:
                best = (v, R)
    return best
