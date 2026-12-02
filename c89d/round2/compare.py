"""Convert the three native outputs to anchored polynomials and compare exact values."""
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
import hashlib
import json
import sys


def read(path):
    return json.loads(path.read_text())


def positive(hist):
    assert all(count >= 0 and Fraction(count).denominator == 1 for count in hist.values())
    return {int(k): int(c) for k, c in hist.items() if c}


def b_hist(path):
    counts = Counter()
    for line in path.read_text().splitlines():
        kind, *fields = line.split()
        if kind == "P":
            size, power, extra1, extra2, count = map(int, fields)
            assert extra1 == extra2 == 0 and 1 <= size <= 7
            counts[power] += Fraction(count, size)
        else:
            assert kind == "C"
    return positive(counts)


def walsh_hists(path):
    red, blue = Counter(), Counter()
    for line in path.read_text().splitlines():
        kind, *fields = line.split()
        if kind == "B":
            power, count = map(int, fields)
            blue[power] += count
        else:
            assert kind == "R"
            m, t, count = map(int, fields)
            # c (1+p)^(m-t) (1-p)^t in the producer's signed Walsh basis.
            for a in range(m - t + 1):
                for b in range(t + 1):
                    red[a+b] += count * comb(m-t, a) * comb(t, b) * (-1)**b
    return [positive(red), positive(blue)]


def referee_hist(path):
    out = read(path)
    assert (out["n"], out["t"], out["L"]) == (1024, 7, 1)
    counts = {}
    for power, extra, count in out["coeffs"]:
        assert extra == 0 and power not in counts
        counts[power] = int(count)
    return positive(counts)


def density(hists, weight):
    red, blue = hists
    total = (sum(c * weight**e for e, c in red.items()) +
             sum(c * (1-weight)**e for e, c in blue.items()))
    return Fraction(total, 1024**6)


def van_horn_table():
    """Translate the W, G and switched background in the posted VH2026b row."""
    for z in range(1024):
        pairs = [(z >> (2*i)) & 3 for i in range(4)]
        n1 = sum(a in (1, 2) for a in pairs)
        n2 = pairs.count(3)
        b8, b9 = (z >> 8) & 1, z >> 9
        q = (n2 + (b8 | b9)) % 2
        f = (b8 and n1 == 0 and n2 % 2 == 0) or (not b8 and b9 and n1 == 4)
        g = (b8 and n1 == 0 and n2 % 2 == 1) or (not b8 and not b9 and n1 == 4)
        w = z != 0 and not b8 and not b9 and n1 == 0 and n2 % 2 == 0
        if w:
            yield Fraction(496309, 500000)
        elif g:
            yield Fraction(18003, 125000)
        else:
            yield Fraction(1 - (q ^ bool(f or g)))


def main(scratch, packet, archived=False):
    out = scratch if archived else scratch.joinpath("validation")
    cert = packet.joinpath("cert/construction_c89d_r2.json")
    digest = hashlib.sha256(cert.read_bytes()).hexdigest()
    assert digest == "17d22c005f65ff21cc906dbc4f6e240c9c61e73d0e7beb67975e4e98d9b2dd6d"
    doc = read(cert)
    q = [Fraction(v) for v in doc["red_density"]]
    weight = Fraction(doc["p"])
    assert len(q) == 1024 and q[0] == 1 and weight == Fraction(17163, 957296)
    assert Counter(q) == {0: 272, 1: 496, weight: 256}
    assert [int(x) if x in (0, 1) else 2 for x in q] == list(map(int, (scratch.joinpath("types.raw")).read_text().split()))
    base = scratch if archived else scratch.joinpath("referee/work")
    for col in ["red", "blue"]:
        parts, classes, *encoded = map(int, base.joinpath(f"cand_{col}.txt").read_text().split())
        assert (parts, classes) == (1024, 1)
        probabilities = q if col == "red" else [1-x for x in q]
        assert encoded == [0 if x == 1 else -1 if x == 0 else 1 for x in probabilities]

    colors = ["red", "blue"]
    counters = {
        "referee": [referee_hist(out.joinpath(f"cand_{col}.stdout")) for col in colors],
        "counter_B": [b_hist(out.joinpath(f"B_{col}.wclq")) for col in colors],
        "Walsh": walsh_hists(out.joinpath("walsh.stdout")),
    }
    outputs = {name: density(hists, weight) for name, hists in counters.items()}
    value = outputs["referee"]
    assert all(v == value for v in outputs.values())
    assert value == Fraction(doc["value"]["density"]) == Fraction(read(out.joinpath("cand_value.json"))["density"])
    assert all(hists == counters["referee"] for hists in counters.values())
    assert [len(h) for h in counters["referee"]] == [13, 4]
    for name in ["sparse_16_B", "sparse_16_walsh", "sparse_16_B_factor"]:
        saved = [positive(h) for h in read(packet.joinpath(f"cert/{name}.json"))]
        assert saved == counters["referee"]
    assert [positive(doc["counts"][f"{col}_coefficients"]) for col in colors] == counters["referee"]

    old = read(packet.joinpath("cert/construction_c89d_r1_final.json"))
    assert list(van_horn_table()) == list(map(Fraction, old["red_density"]))
    ref495 = Fraction(17340789262384175766202131160955524551429761381999546842924002029216323978028668915928247117391967396260902910231148178438673, 2**157 * 5**119)
    dem = Fraction(17892498547396301571433305579749092102520027990047780351849883673706825992735643221635982037755183738424912302444299812642873, 2**157 * 5**119)
    assert Fraction(read(out.joinpath("dem_value.json"))["density"]) == dem
    assert Fraction(read(out.joinpath("r1_value.json"))["density"]) == ref495
    scaled = value * 2**20
    ceiling = Fraction("0.661372438711")
    assert ceiling - Fraction(1, 10**12) < scaled <= ceiling
    assert value < ref495 < dem
    for x, prefix in [(scaled, "0.661372438710972072"),
                      ((ref495-value)*2**20, "0.000126175118990687"),
                      ((dem-value)*2**20, "0.021172214128547488")]:
        places = len(prefix.split(".")[1])
        assert Fraction(prefix) <= x < Fraction(prefix) + Fraction(1, 10**places)
    pure = density(counters["referee"], Fraction(0)) * 2**20
    assert pure == Fraction(2816479, 2**22)
    assert density(counters["referee"], Fraction(weight, 2)) != value
    return {
        "certificate_sha256": digest,
        "ordinary_density_by_counter": {k: str(v) for k, v in outputs.items()},
        "scaled_density": str(scaled),
        "scaled_upper_endpoint": str(ceiling),
        "scaled_rounding_slack": str(ceiling-scaled),
        "scaled_gaps_to_exact_controls": {"VH2026b": str((ref495-value)*2**20), "Dem2026": str((dem-value)*2**20)},
        "control_ordinary_densities": {"VH2026b": str(ref495), "Dem2026": str(dem)},
        "registered_control_table_mismatches": 0,
        "candidate_terms_red_blue": [13, 4],
        "scaled_pure_corner": str(pure),
        "half_weight_changes_result": True,
    }


if __name__ == "__main__":
    if sys.argv[1:] == ["--archived"]:
        packet = Path(__file__).resolve().parent
        result = main(packet.joinpath("release_validation"), packet, archived=True)
    else:
        result = main(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(result, indent=2))
