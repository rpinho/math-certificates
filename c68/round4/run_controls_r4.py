#!/usr/bin/env python3
"""
Negative-control harness for the C_68 >= 4519/10000 certificate.
Generates 12 tampered certificates (11 from record_0.4519.json + 1 exact sum(w_j)!=R
control on Kirschenman's cal_kirszbraun_0.446.json when --cal446 is provided) and
verifies that:
  - Verifier A: separately written verify_arb320.py (Python + python-flint Arb, 320-bit)
  - Verifier B (when --mpfr / VERIFY_MPFR is provided): [Kir2026]'s unmodified verify_mpfr
reject every tampered certificate.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


SCRIPT_DIR = Path(__file__).resolve().parent
VERIFIER_A = SCRIPT_DIR / "verify_arb320.py"


def fstr(f: Fraction) -> str:
    return f"{f.numerator}/{f.denominator}"


def generate_controls(record_path: Path, out_dir: Path, cal446_path: Path | None) -> list[tuple[str, str, Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    with record_path.open("r", encoding="utf-8") as f:
        base = json.load(f)

    cases: list[tuple[str, str, Path]] = []

    def add_case(cid: str, desc: str, mut_cert: dict) -> None:
        mut_cert["name"] = cid
        p = out_dir / f"{cid}.json"
        with p.open("w", encoding="utf-8") as fh:
            json.dump(mut_cert, fh, indent=2)
            fh.write("\n")
        cases.append((cid, desc, p))

    # 1. Inflated c upward past margin
    c1 = copy.deepcopy(base)
    c_new = Fraction(46, 100)
    c1["c"] = fstr(c_new)
    c1["atoms"][0]["t"] = fstr(c_new * c_new)
    add_case("neg01_inflated_c", "Inflated c from 4519/10000 to 46/100 (t_0 = c^2)", c1)

    # 2. Overstated K_tail by +1%
    c2 = copy.deepcopy(base)
    kt = Fraction(c2["K_tail"]) * Fraction(101, 100)
    c2["K_tail"] = fstr(kt)
    add_case("neg02_overstated_K_tail", "Overstated analytic tail slope K_tail by +1%", c2)

    # 3. Inflated MJ delta_1 by +5%
    c3 = copy.deepcopy(base)
    d1 = Fraction(c3["atoms"][1]["delta"]) * Fraction(105, 100)
    c3["atoms"][1]["delta"] = fstr(d1)
    add_case("neg03_inflated_mj_delta", "Inflated Minkowski-Jensen bonus delta_1 by +5%", c3)

    # 4. M0 deficit (shrink w_0 by 2e-4)
    c4 = copy.deepcopy(base)
    c4["atoms"][0]["w"] = fstr(Fraction(c4["atoms"][0]["w"]) - Fraction(2, 10000))
    add_case("neg04_m0_deficit", "Shrank w_0 by 2e-4 breaking M0 zeroth-moment >= R", c4)

    # 5. M0 total mass overflow (inflate w_0 by +0.015)
    c5 = copy.deepcopy(base)
    c5["atoms"][0]["w"] = fstr(Fraction(c5["atoms"][0]["w"]) + Fraction(15, 1000))
    add_case("neg05_m0_mass_exceeded", "Inflated w_0 by +0.015 breaking sum(w_j) <= R", c5)

    # 6. Perturb atom weight on exact-mass calibration so sum(w_j) != R (optional external source)
    if cal446_path is not None:
        with cal446_path.open("r", encoding="utf-8") as f:
            cal446 = json.load(f)
        c6 = copy.deepcopy(cal446)
        c6["atoms"][0]["w"] = fstr(Fraction(c6["atoms"][0]["w"]) + Fraction(1, 100000))
        add_case("neg06_weight_sum_ne_R", "Perturbed w_0 by +1e-5 on 0.446 cert so sum(w_j) != R", c6)

    # 7. Broken K1 tail (drop K1 from 17515 to 10000)
    c7 = copy.deepcopy(base)
    c7["K1"] = 10000
    add_case("neg07_k1_tail_broken", "Reduced K1 cutoff from 17515 to 10000 breaking M1 tail", c7)

    # 8. Broken K2 tail (drop K2 from 27333 to 5000)
    c8 = copy.deepcopy(base)
    c8["K2"] = 5000
    add_case("neg08_k2_tail_broken", "Reduced K2 cutoff from 27333 to 5000 breaking M2 tail", c8)

    # 9. Negative atom weight
    c9 = copy.deepcopy(base)
    c9["atoms"][6]["w"] = fstr(-Fraction(c9["atoms"][6]["w"]))
    add_case("neg09_negative_weight", "Flipped sign of atom weight w_6 (non-positive measure)", c9)

    # 10. Boundary bonus at t_0 = c^2
    c10 = copy.deepcopy(base)
    c10["atoms"][0]["eta"] = "1/1000000"
    c10["atoms"][0]["delta"] = "1/1000"
    add_case("neg10_boundary_bonus", "Added invalid nonzero bonus at inner boundary t_0 = c^2", c10)

    # 11. Wrong mode with nonzero MJ bonus
    c11 = copy.deepcopy(base)
    c11["mode"] = "exact_kirszbraun"
    add_case("neg11_wrong_mode_bonus", "Declared exact_kirszbraun mode while retaining nonzero MJ deltas", c11)

    # 12. Finite M1 moment violation (shift interior atom t_2 downward)
    c12 = copy.deepcopy(base)
    c12["atoms"][2]["t"] = fstr(Fraction(c12["atoms"][2]["t"]) - Fraction(1, 100))
    add_case("neg12_m1_violation", "Shifted interior atom t_2 downward by 0.01 breaking M1", c12)

    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description="Run negative controls for C68 round4 certificate.")
    parser.add_argument(
        "record",
        nargs="?",
        default=str(SCRIPT_DIR / "certificates" / "record_0.4519.json"),
        help="Path to the certificate JSON.",
    )
    parser.add_argument(
        "--mpfr",
        default=os.environ.get("VERIFY_MPFR", ""),
        help="Optional path to Kirschenman's unmodified verify_mpfr binary.",
    )
    parser.add_argument(
        "--cal446",
        default=os.environ.get("CAL_446", ""),
        help="Optional path to Kirschenman's cal_kirszbraun_0.446.json for neg06.",
    )
    parser.add_argument(
        "--out-dir",
        default="",
        help="Directory for generated tampered certificates (defaults to a temporary directory).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Max parallel workers (default: 4).",
    )
    args = parser.parse_args()

    record_path = Path(args.record).resolve()
    mpfr_path = Path(args.mpfr).resolve() if args.mpfr else None
    cal446_path = Path(args.cal446).resolve() if args.cal446 else None

    if mpfr_path is not None and not mpfr_path.is_file():
        sys.exit(f"ERROR: verify_mpfr not found at {mpfr_path}")
    if cal446_path is not None and not cal446_path.is_file():
        sys.exit(f"ERROR: cal_kirszbraun_0.446.json not found at {cal446_path}")

    def run_one(case: tuple[str, str, Path]):
        cid, desc, path = case
        t0 = time.time()
        env = os.environ.copy()
        env["VERIFY_WORKERS"] = "1"
        rA = subprocess.run([sys.executable, str(VERIFIER_A), str(path)], capture_output=True, text=True, env=env)
        errA = (rA.stderr or rA.stdout).strip().splitlines()[-1] if (rA.stderr or rA.stdout).strip() else f"rc={rA.returncode}"
        if mpfr_path is not None:
            rB = subprocess.run([str(mpfr_path), str(path)], capture_output=True, text=True)
            errB = (rB.stderr or rB.stdout).strip().splitlines()[-1] if (rB.stderr or rB.stdout).strip() else f"rc={rB.returncode}"
            ok = (rA.returncode != 0) and (rB.returncode != 0)
            rcB = rB.returncode
        else:
            ok = rA.returncode != 0
            rcB = None
            errB = "(skipped: --mpfr not supplied)"
        return cid, desc, ok, rA.returncode, rcB, errA, errB, time.time() - t0

    def execute(out_dir: Path) -> int:
        cases = generate_controls(record_path, out_dir, cal446_path)
        print(f"Generated {len(cases)} negative controls in {out_dir}", flush=True)
        passed = 0
        with ThreadPoolExecutor(max_workers=max(1, min(4, args.workers))) as ex:
            for cid, desc, ok, rcA, rcB, errA, errB, dt in ex.map(run_one, cases):
                status = "REJECTED" if ok else f"FAIL (rcA={rcA}, rcB={rcB})"
                print(f"  [{status}] {cid}: {desc} [{dt:.1f}s]", flush=True)
                print(f"     Arb-320:  {errA}", flush=True)
                if mpfr_path is not None:
                    print(f"     MPFR-320: {errB}", flush=True)
                if ok:
                    passed += 1
        which = "BOTH Verifier A (Arb-320) and Verifier B (MPFR-320)" if mpfr_path else "Verifier A (Arb-320)"
        print(f"\nNegative Controls Summary: {passed}/{len(cases)} rejected by {which}.", flush=True)
        return 0 if passed == len(cases) else 1

    if args.out_dir:
        rc = execute(Path(args.out_dir).resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="c68_r4_controls_") as tmp:
            rc = execute(Path(tmp))
    sys.exit(rc)


if __name__ == "__main__":
    main()
