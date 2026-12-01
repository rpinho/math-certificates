#!/usr/bin/env python3
"""Exact rational check of header parameters, rotation domains, and margins for C13b > 8367/10000."""
from fractions import Fraction
import json
import sys


def main() -> None:
    hdr_path = sys.argv[1] if len(sys.argv) > 1 else "certificates/cert_c3579_083670.hdr.json"
    with open(hdr_path, "r", encoding="utf-8") as f:
        hdr = json.load(f)

    tau = Fraction(hdr["tau"])
    texcl = Fraction(hdr["texcl"])
    bodies = hdr["bodies"]
    kg = hdr["KG"]
    md = hdr["MD"]
    domain = [[Fraction(a), Fraction(b)] for a, b in hdr["domain"]]

    assert bodies == [3, 5, 7, 9], f"unexpected bodies: {bodies}"
    assert kg == 32, f"unexpected KG: {kg}"
    assert md == 65536, f"unexpected MD: {md}"
    assert tau == Fraction(8367, 10000), f"unexpected tau: {tau}"
    assert texcl == Fraction(27, 128), f"unexpected texcl: {texcl}"

    expected_domain = [
        [-texcl, texcl],
        [Fraction(0), texcl],
        [-texcl, texcl],
        [-texcl, texcl],
        [Fraction(0), Fraction(161, 128)],
        [-texcl, texcl],
        [-texcl, texcl],
        [Fraction(0), Fraction(921, 1024)],
        [-texcl, texcl],
        [-texcl, texcl],
        [Fraction(0), Fraction(179, 256)],
    ]
    assert domain == expected_domain, f"domain mismatch: {domain}"

    # Exact rotation-range checks using Archimedes' bound pi < 22/7
    pi_hi = Fraction(22, 7)
    rot_checks = {
        5: (Fraction(161, 128), Fraction(161, 128) - 2 * pi_hi / 5),
        7: (Fraction(921, 1024), Fraction(921, 1024) - 2 * pi_hi / 7),
        9: (Fraction(179, 256), Fraction(179, 256) - 2 * pi_hi / 9),
    }
    for n, (ub, diff) in rot_checks.items():
        assert diff > 0, f"rotation range too small for B_{n}: {diff}"

    kir = Fraction(16729, 20000)
    tomar = Fraction(8366, 10000)
    mishra = Fraction(8344, 10000)
    bs = Fraction(832, 1000)

    margin_kir = tau - kir
    margin_tomar = tau - tomar
    margin_mishra = tau - mishra
    margin_bs = tau - bs

    assert margin_kir == Fraction(1, 4000)
    assert margin_tomar == Fraction(1, 10000)
    assert margin_mishra == Fraction(23, 10000)
    assert margin_bs == Fraction(47, 10000)

    # Exact arc grid point count: n * (KG - 1) for each body n in [3, 5, 7, 9]
    arc_counts = {n: n * (kg - 1) for n in bodies}
    total_arc = sum(arc_counts.values())
    assert total_arc == 744

    # Exact binary tree node identity: 2 * leaves - 1
    leaves = hdr["search_stats"]["leaves"]
    assert leaves == 2432400
    expected_nodes = 2 * leaves - 1
    assert expected_nodes == 4864799

    print("PASS: exact rational parameter, rotation-range, and margin check")
    print(f"tau = {tau} = {tau.numerator}/{tau.denominator}")
    print(f"texcl = {texcl} = {texcl.numerator}/{texcl.denominator}")
    print(f"bodies = {bodies}, KG = {kg}, MD = {md}, total_arc_points = {total_arc}")
    for n, (ub, diff) in rot_checks.items():
        print(f"rot_B{n}: {ub} - 2*(22/7)/{n} = {diff} > 0")
    print(f"margin_over_Kir2026 (16729/20000) = {margin_kir} = 0.00025")
    print(f"margin_over_Tomar2026 (8366/10000) = {margin_tomar} = 0.00010")
    print(f"margin_over_M2026 (8344/10000) = {margin_mishra} = 0.0023")
    print(f"margin_over_BS2005 (832/1000) = {margin_bs} = 0.0047")
    print(f"leaves = {leaves}, full_binary_tree_nodes = {expected_nodes}")


if __name__ == "__main__":
    main()
