#!/usr/bin/env python3
"""Exact rational comparison of the C68 round4 certificate against prior bounds."""
from fractions import Fraction
import json
from pathlib import Path


def main() -> None:
    cert_path = Path(__file__).resolve().parent / "certificates" / "record_0.4519.json"
    cert = json.loads(cert_path.read_text(encoding="utf-8"))
    c = Fraction(cert["c"])
    assert c == Fraction(4519, 10000), f"unexpected c: {c}"

    kir = Fraction(901, 2000)
    pin_b = Fraction(447, 1000)
    pat = Fraction(223, 500)
    pin_a = Fraction(54, 125)
    wik = Fraction(4263, 10000)

    margins = {
        "Kir2026": c - kir,
        "Pin2026b": c - pin_b,
        "Pat2026": c - pat,
        "Pin2026": c - pin_a,
        "Wik2026": c - wik,
    }
    assert margins["Kir2026"] == Fraction(7, 5000)
    assert margins["Pin2026b"] == Fraction(49, 10000)
    assert margins["Pat2026"] == Fraction(59, 10000)
    assert margins["Pin2026"] == Fraction(199, 10000)
    assert margins["Wik2026"] == Fraction(16, 625)

    atoms = cert["atoms"]
    bonus_count = sum(1 for a in atoms if Fraction(a.get("delta", "0")) > 0)
    assert len(atoms) == 16
    assert bonus_count == 5
    assert cert["K1"] == 17515
    assert cert["K2"] == 27333
    assert cert["N_green"] == 3
    assert cert["mj_grid"]["n_R"] == 80
    assert cert["mj_grid"]["n_th"] == 500
    assert cert["mj_grid"]["n_sub"] == 6
    assert Fraction(cert["mj_grid"]["dR_max"]) == Fraction(7, 5)

    for k, v in margins.items():
        print(f"margin over {k}: {v} = {float(v):.4f}")
    print("COMPARISON PASS")


if __name__ == "__main__":
    main()
