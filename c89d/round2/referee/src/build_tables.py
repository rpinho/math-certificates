"""Build density tables (data only) and write k7count type files.

(b) Rebuilds the candidate's 1024-entry table from the rule in ../c89d_r2/REPORT.md and
compares it entry by entry with ../c89d_r2/cert/construction_c89d_r2.json (read as data).
Also writes type files for the controls (Dem2026, round-one/#495, DFL2012) and a perturbed table.
"""
import json, os, sys, hashlib
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "work")
os.makedirs(W, exist_ok=True)
P = Fr(17163, 957296)


def bit(z, i):
    return (z >> i) & 1


def rule_report(z):
    Q = (bit(z, 0) & bit(z, 1)) ^ (bit(z, 2) & bit(z, 3)) ^ (bit(z, 4) & bit(z, 5)) ^ (bit(z, 6) & bit(z, 7)) ^ (bit(z, 8) | bit(z, 9))
    S = int(all((bit(z, 2 * i) ^ bit(z, 2 * i + 1)) == 1 - bit(z, 8) for i in range(4)))
    if Q ^ S == 0:
        return Fr(1)
    return P if bin(z & 0xFF).count("1") % 2 == 1 else Fr(0)


def write_types(name, q, n):
    """q: list of Fractions. Red: 1 -> hard(0), 0 -> absent(-1), other -> variable index by value.
    Blue: q=0 -> hard, q=1 -> absent, other -> variable (1-value)."""
    vals = sorted({v for v in q if v not in (0, 1)})
    assert len(vals) <= 2, vals
    idx = {v: i + 1 for i, v in enumerate(vals)}
    red = [0 if v == 1 else (-1 if v == 0 else idx[v]) for v in q]
    blue = [0 if v == 0 else (-1 if v == 1 else idx[v]) for v in q]
    for col, ty in (("red", red), ("blue", blue)):
        open(os.path.join(W, f"{name}_{col}.txt"), "w").write(f"{n} {len(vals)}\n" + " ".join(map(str, ty)) + "\n")
    json.dump({"n": n, "vars": [str(v) for v in vals]}, open(os.path.join(W, f"{name}_vars.json"), "w"))
    return vals


def checks_qtable(q, n):
    assert len(q) == n
    assert all(0 <= v <= 1 for v in q), "range"
    assert q[0] == 1, "diagonal red"
    # symmetry: q(x^y) is symmetric in x,y by construction (XOR is commutative); nothing else to check


def main():
    out = {}
    # ---- (b) candidate
    cfile = os.path.join(ROOT, "..", "c89d_r2", "cert", "construction_c89d_r2.json")
    raw = open(cfile, "rb").read()
    out["candidate_sha256"] = hashlib.sha256(raw).hexdigest()
    C = json.loads(raw)
    q_rule = [rule_report(z) for z in range(1024)]
    q_file = [Fr(s) for s in C["red_density"]]
    mism = [z for z in range(1024) if q_rule[z] != q_file[z]]
    lab = C["table"]  # integer labels -2 red 1, -1 red 0, 0 red p
    labmap = {-2: Fr(1), -1: Fr(0), 0: Fr(C["p"])}
    mism_lab = [z for z in range(1024) if labmap[lab[z]] != q_rule[z]]
    out["candidate"] = {
        "p_in_file": C["p"],
        "entries_compared": 1024,
        "mismatches_rule_vs_red_density": len(mism),
        "mismatches_rule_vs_integer_labels": len(mism_lab),
        "class_sizes_rule": {"hard_red": sum(v == 1 for v in q_rule), "hard_blue": sum(v == 0 for v in q_rule),
                              "fractional": sum(v == P for v in q_rule)},
        "class_sizes_file_claimed": C["class_sizes"],
        "q0": str(q_rule[0]),
    }
    checks_qtable(q_rule, 1024)
    write_types("cand", q_rule, 1024)
    # rows check: also verify that the producer's alternative (a,b) wording in the file is not needed
    # ---- controls
    D = json.load(open(os.path.join(ROOT, "dl", "dem", "construction.json")))
    qd = [Fr(s) for s in D["red_density"]]
    checks_qtable(qd, 1024)
    out["dem2026_vars"] = [str(v) for v in write_types("dem", qd, 1024)]
    R1 = json.load(open(os.path.join(ROOT, "..", "c89d_r1", "cert", "construction_c89d_r1_final.json")))
    q1 = [Fr(s) for s in R1["red_density"]]
    checks_qtable(q1, 1024)
    out["r1_vars"] = [str(v) for v in write_types("r1", q1, 1024)]
    # DFL2012: Cayley graph on Z_2^11, x ~ y iff |x xor y| in {3,4,7,8,10,11}, red inside blocks.
    S = {3, 4, 7, 8, 10, 11}
    adj = [bin(z).count("1") in S for z in range(2048)]
    # option A: adjacency = blue (non-adjacent incl. 0 red); option B: adjacency = red, plus red inside blocks
    qA = [Fr(0) if a else Fr(1) for a in adj]
    qB = [Fr(1) if (a or z == 0) else Fr(0) for z, a in enumerate(adj)]
    write_types("dflA", qA, 2048)
    write_types("dflB", qB, 2048)
    # perturbed candidate: flip the single hard-blue difference with smallest index to hard red
    zflip = min(z for z in range(1024) if q_rule[z] == 0)
    qp = list(q_rule)
    qp[zflip] = Fr(1)
    write_types("pert", qp, 1024)
    out["perturbation"] = {"difference_flipped_blue_to_red": zflip}
    json.dump(out, open(os.path.join(W, "tables.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
