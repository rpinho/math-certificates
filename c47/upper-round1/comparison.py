#!/usr/bin/env python3
"""Exact rational parameter and margin check for C47 upper-round1."""
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

EXPECTED_SHA256 = "a0895078f6a1b3d75b25846d7ec3bf70e453e686b53076b834711a4855d71d5e"


def main() -> None:
    cert_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "certificates" / "C47-upper-new.json"
    raw = cert_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == EXPECTED_SHA256, f"SHA-256 mismatch: {digest}"

    data = json.loads(raw.decode("utf-8"))
    alpha = Fraction(data["alpha"])
    R = Fraction(data["R"])
    h = Fraction(data["h"])
    c = Fraction(data["c"])
    bound = Fraction(data["bound"])
    weights = {k: Fraction(v) for k, v in data["a"].items()}
    max_idx = max(int(k.split(",")[0]) for k, v in weights.items() if v != 0)

    assert alpha == Fraction(47, 40), alpha
    assert R == Fraction(33, 20), R
    assert h == Fraction(1, 32), h
    assert c == Fraction(179929097, 100000000), c
    assert bound == Fraction(1149, 320), bound
    assert len(weights) == 1076, len(weights)
    assert max_idx == 65, max_idx

    kir = Fraction(3590869, 1000000)
    tom = Fraction(359123, 100000)
    lin = Fraction(3879, 1000)

    m_kir = kir - bound
    m_tom = tom - bound
    m_lin = lin - bound

    assert m_kir == Fraction(61, 250000), m_kir
    assert m_tom == Fraction(121, 200000), m_tom
    assert m_lin == Fraction(2307, 8000), m_lin

    out = {
        "sha256": digest,
        "alpha": str(alpha),
        "R": str(R),
        "h": str(h),
        "c": str(c),
        "bound": str(bound),
        "bound_decimal": "3.590625",
        "weight_count": len(weights),
        "max_index": max_idx,
        "margin_over_kir2026": str(m_kir),
        "margin_over_kir2026_decimal": "0.000244",
        "margin_over_tom2026": str(m_tom),
        "margin_over_tom2026_decimal": "0.000605",
        "margin_over_lin2026": str(m_lin),
        "margin_over_lin2026_decimal": "0.288375",
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
