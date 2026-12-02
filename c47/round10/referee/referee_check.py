"""Exact C47 referee. Inputs are rational data, never executable modules."""
import hashlib
import json
import sys
from bisect import bisect_left, bisect_right
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import chain
from math import ceil, lcm
from pathlib import Path

TARGETS = {
    "baseline": ("8d140ec8ff97b222200c7d3def728f0569ee01c6c6061e1f2888faca7446b596",
                 "1.7069150840375",
                 "5718898815054559010101290961477464828771919605743034662855581/3350429595786986054442931540692054277491785728000000000000000"),
    "candidate": ("81a2da8021d8bad4b30371e60b5b3a158737ec535131b9f6a925ba4418fa54c6",
                  "1.7070088508278",
                  "71490162176050455516978144942234743464163519001788796704943829/41880369947337325680536644258650678468647321600000000000000000"),
}


def require(test, description):
    if not test:
        raise ValueError(description)


def decimal(q):
    with localcontext() as ctx:
        ctx.prec = 60
        return str(Decimal(q.numerator) / Decimal(q.denominator))


def scale(values):
    return lcm(*(v.denominator for v in values))


def integer(q, denominator):
    factor, remainder = divmod(denominator, q.denominator)
    require(remainder == 0, "inexact integer conversion")
    return q.numerator * factor


def union_area(rects):
    """Exact x sweep. Tree nodes count full covers of an interval of y-strips."""
    ys = sorted({y for _, _, a, b in rects for y in (a, b)})
    index = {y: i for i, y in enumerate(ys)}
    events = sorted((x, delta, index[a], index[b])
                    for left, right, a, b in rects
                    for x, delta in ((left, 1), (right, -1)))
    count = [0] * (4 * len(ys))
    length = count.copy()

    def update(node, lo, hi, a, b, delta):
        if a <= lo and hi <= b:
            count[node] += delta
            require(count[node] >= 0, "unmatched rectangle edge")
        else:
            mid = (lo + hi) // 2
            if a < mid:
                update(2*node, lo, mid, a, b, delta)
            if b > mid:
                update(2*node+1, mid, hi, a, b, delta)
        if count[node]:
            length[node] = ys[hi] - ys[lo]
        elif hi == lo+1:
            length[node] = 0
        else:
            length[node] = length[2*node] + length[2*node+1]

    area = 0
    last = events[0][0]
    for x, delta, a, b in events:
        area += (x-last) * length[1]
        update(1, 0, len(ys)-1, a, b, delta)
        last = x
    require(not any(count) and length[1] == 0, "unclosed sweep")
    return area


def box_sums(pts, boxes, px, py):
    """Closed range sums over exactly enough half-open tiles to enclose all boxes."""
    ix0 = min(b[0] for b in boxes) // px
    ix1 = max(b[1] for b in boxes) // px
    iy0 = min(b[2] for b in boxes) // py
    iy1 = max(b[3] for b in boxes) // py
    images = sorted((x+i*px, y+j*py, m) for x, y, m in pts
                    for i in range(ix0, ix1+1) for j in range(iy0, iy1+1))
    xs = [p[0] for p in images]
    masses = []
    for left, right, bottom, top in boxes:
        lo, hi = bisect_left(xs, left), bisect_right(xs, right)
        masses.append(sum(m for _, y, m in images[lo:hi] if bottom <= y <= top))
    return masses, (ix0, ix1, iy0, iy1)


def verify(mode, cert, finite):
    digest, target_text, expected = TARGETS[mode]
    raw = Path(cert).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "certificate SHA-256")
    d = json.loads(raw)
    params = json.loads(Path(finite).read_bytes(), parse_float=Decimal)
    require(d["format"] == "c47-witness-rectangles-v1", "format")
    measure = d["measure"]
    px, py, level = (F(measure[k]) for k in ("Px", "Py", "lam"))
    require(px > 0 and py > 0 and level == 1, "periods and level")
    points = [tuple(map(F, row)) for row in measure["pts"]]
    require(all(0 <= x < px and 0 <= y < py and m > 0 for x,y,m in points),
            "atom sign or half-open representative")
    require(len({(x,y) for x,y,m in points}) == len(points), "duplicate atom")
    boxes, radii, rects = [], [], []
    for row in d["witnesses"]:
        boxes.append(tuple(map(F, row["box"])))
        radii.append(F(row["radius"]))
        rects.append(tuple(map(F, row["rectangle"])))
    D = scale(chain((px, py), (v for x,y,m in points for v in (x,y)),
                    *boxes, *rects, radii))
    W = scale(m for x,y,m in points)
    pts = [(integer(x,D), integer(y,D), integer(m,W)) for x,y,m in points]
    B = [tuple(integer(v,D) for v in box) for box in boxes]
    R = [tuple(integer(v,D) for v in rect) for rect in rects]
    X, Y = integer(px,D), integer(py,D)
    masses, tiles = box_sums(pts, B, X, Y)
    eps = F(params["smear_radius"])
    require(eps > 0, "smear radius")
    slacks, smeared = [], []
    boundary_rects = cross_boxes = ties = 0
    for i, (box, rect, r, mass_int) in enumerate(zip(B,R,radii,masses,strict=True)):
        a,b,c,d = box
        l,h,s,t = rect
        require(a <= b and c <= d and r > 0, f"witness {i} dimensions")
        require(0 <= l < h <= X and 0 <= s < t <= Y, f"witness {i} centre cell")
        radius_int = integer(r,D)
        reach = max(h-a, b-l, t-c, d-s)
        require(reach <= radius_int, f"witness {i} containment")
        mass = F(mass_int,W)
        slacks.append(mass - 4*level*r*r)
        smeared.append(mass - 4*level*(r+eps)**2)
        require(slacks[-1] > 0 and smeared[-1] > 0, f"witness {i} margin")
        boundary_rects += l==0 or h==X or s==0 or t==Y
        cross_boxes += a < 0 or b >= X or c < 0 or d >= Y
        ties += reach == radius_int

    A = F(union_area(R), D*D)
    M = F(sum(p[2] for p in pts),W)
    q = level*A/M
    target = F(target_text)
    require(q == F(expected) and 0 < A <= px*py, "union/mass comparison")
    k = ceil(max(radii)/min(px,py))
    n = params["block_side_cells"]
    require(k == params["boundary_cells"] == 2 and n > 2*k, "retained cells")
    require(n == (188354898718809 if mode=="candidate" else 516653004122147), "N")
    finite_q = q*F(n-2*k,n)**2
    require(params["artifact_sha256"] == digest and F(params["claim"]) == target,
            "finite file binding and claim")
    require(F(params["maximum_witness_radius"]) == max(radii), "maximum radius")
    require(F(params["finite_function_L1_norm"]) == n*n*M, "norm")
    require(params["finite_atom_count"] == n*n*len(pts), "finite count")
    require(F(params["finite_ratio_lower_bound"]) == finite_q > target, "finite ratio")
    uniform_cost = 4*level*(2*max(radii)+1)*eps
    require(eps <= 1 and uniform_cost < min(slacks), "uniform smear bound")
    return dict(sha256=digest, atoms=len(pts), witnesses=len(R), Px=px, Py=py,
                lam=level, mass=M, area=A, cell_minus_union=px*py-A, ratio=q,
                ratio_decimal=decimal(q), tile_range=tiles, out_of_cell_atoms=0,
                duplicate_locations=0, nonpositive_masses=0, min_mass=min(p[2] for p in points),
                wrapped_centre_rectangles=0, edge_touching_rectangles=boundary_rects,
                boxes_meeting_other_tiles=cross_boxes, containment_equalities=ties,
                min_radius=min(radii), max_radius=max(radii), min_slack=min(slacks),
                min_slack_row=slacks.index(min(slacks)), epsilon=eps,
                uniform_smear_cost=uniform_cost, min_smeared_slack=min(smeared),
                min_smeared_slack_row=smeared.index(min(smeared)), k=k,N=n,
                finite_atoms=n*n*len(pts), L1=n*n*M, finite_bound=finite_q,
                finite_decimal=decimal(finite_q), finite_margin=finite_q-target,
                finite_margin_decimal=decimal(finite_q-target),
                finite_display_field=str(params["finite_ratio_float"]),
                periodic_margin=q-target, floor_13=(q*10**13)//1,
                nearest_13=round(q*10**13))


if __name__ == "__main__":
    print(json.dumps(verify(*sys.argv[1:]), default=str, indent=2))
