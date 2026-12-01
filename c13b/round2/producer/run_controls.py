#!/usr/bin/env python3
"""
Negative controls harness for 5-body C13b certificate (D + B3 + B5 + B7 + B9):
Runs 12 tampered certificates/headers through BOTH
  - Verifier A: unmodified [Kir2026] verify/verify_arb.py (128-bit python-flint Arb)
  - Verifier C: our independently written verify_indep (256-bit C/MPFR + GMP mpq_t)
and asserts that BOTH checkers reject every single control (non-zero exit code).

Usage:
  python run_controls.py MAIN_HDR.json MAIN_CERT.bin CAL_HDR.json CAL_CERT.bin WORKDIR OUT.txt
"""
import sys, os, json, struct, subprocess

main_hdr_p, main_cert_p, cal_hdr_p, cal_cert_p, work, out_p = sys.argv[1:7]
PY = sys.executable
VA = [PY, "kir2026_repo/c13b-lower/verify/verify_arb.py"]
VC = ["./verify_indep"]
NPROC = "12"

os.makedirs(work, exist_ok=True)

main_hdr = json.load(open(main_hdr_p))
main_buf = bytearray(open(main_cert_p, "rb").read())

cal_hdr = json.load(open(cal_hdr_p))
cal_buf = bytearray(open(cal_cert_p, "rb").read())
NP_CAL = 2 + 3 * (len(cal_hdr["bodies"]) - 1)

def parse_nodes(buf, NP):
    def payload_end(pos):
        nw = buf[pos]; pos += 1
        for _ in range(nw):
            pos += 8
            n = struct.unpack_from("<H", buf, pos)[0]; pos += 2
            for _ in range(n):
                v = struct.unpack_from("<i", buf, pos)[0]; pos += 4
                if v < 0: pos += 4
        return pos
    nodes = []; pos = 8; pending = 1
    while pending:
        t = buf[pos]; pending -= 1
        if t < NP: nodes.append((pos, "s", pos + 1)); pos += 1; pending += 2
        elif t == 254: nodes.append((pos, "e", pos + 1)); pos += 1
        else: e = payload_end(pos + 1); nodes.append((pos, "l", e)); pos = e
    assert pos == len(buf)
    return nodes

def items_of(buf, p):
    q = p + 1; nw = buf[q]; q += 1; out = []
    for _ in range(nw):
        lp = q; q += 8; npos = q; n = struct.unpack_from("<H", buf, q)[0]; q += 2; its = []
        for _ in range(n):
            v = struct.unpack_from("<i", buf, q)[0]
            if v >= 0: its.append((q, v, False)); q += 4
            else: its.append((q, v, True)); q += 8
        out.append((lp, npos, its))
    return out

cal_nodes = parse_nodes(cal_buf, NP_CAL)
first_single = next(p for (p, t, e) in cal_nodes if t == "l" and cal_buf[p + 1] == 1)
(lp0, npos0, its0) = items_of(cal_buf, first_single)[0]

controls = []
def add(name, desc, cert_bytes, hdr_obj, reuse_cert=None):
    controls.append((name, desc, cert_bytes, hdr_obj, reuse_cert))

# --- Controls directly on MAIN 2,432,400-leaf 5-body certificate (0.83670) ---
# 1. Dropped leaf (truncated tree = gap in 11D cover)
add("C01_main_dropped_leaf_truncated",
    "MAIN 5-body cert truncated by 500 bytes (dropped leaf / incomplete 11D cover)",
    main_buf[:-500], main_hdr)

# 2. Trailing bytes appended to MAIN 5-body cert
add("C02_main_trailing_bytes",
    "MAIN 5-body cert with 16 extra trailing bytes after tree EOF",
    main_buf + b"\x00" * 16, main_hdr)

# 3. Perturb one body (replace B_9 with B_11 in MAIN 5-body header)
h = json.loads(json.dumps(main_hdr)); h["bodies"] = [3, 5, 7, 11]
add("C03_main_perturb_body_b9_to_b11",
    "Perturb body B_9 -> B_11 in MAIN 5-body header (wrong geometry/witness indices)",
    None, h, reuse_cert=main_cert_p)

# 4. Raise tau above certified value (and above exclusion lemma bound) on MAIN 5-body cert
h = json.loads(json.dumps(main_hdr)); h["tau"] = "84/100"
add("C04_main_tau_raised_084",
    "Raise tau on MAIN 5-body cert to 0.84 (above certified bound and exclusion lemma)",
    None, h, reuse_cert=main_cert_p)

# 5. Shrink B_9 rotation domain below 2*pi/9 on MAIN 5-body cert
h = json.loads(json.dumps(main_hdr)); h["domain"][-1][1] = "69/100"
add("C05_main_b9_rotation_short",
    "Shrink B_9 rotation upper bound on MAIN 5-body cert to 69/100 < 2*pi/9",
    None, h, reuse_cert=main_cert_p)

# --- Tight leaf-level & body controls on calibration cert (b35_08347, 5,046 leaves, fast full scan) ---
# 6. Raise tau just 8e-7 above worst leaf (0.834701 > 0.83470023)
h = json.loads(json.dumps(cal_hdr)); h["tau"] = "834701/1000000"
add("C06_cal_tau_raised_8e-7_above_worst_leaf",
    "Raise tau to 0.834701 (just 8e-7 above worst leaf 0.83470023)",
    None, h, reuse_cert=cal_cert_p)

# 7. Dropped bodies: 3-body (D+B3+B5) cert offered at our 5-body 0.83670 claim
h = json.loads(json.dumps(cal_hdr)); h["tau"] = main_hdr["tau"]
add("C07_dropped_bodies_b7_b9",
    "D+B3+B5 certificate offered for tau = 8367/10000 = 0.83670 (B7, B9 dropped)",
    None, h, reuse_cert=cal_cert_p)

# 8. Shrunk translation cut-off (T = 1/8 breaks Lemma 2.2)
h = json.loads(json.dumps(cal_hdr)); h["texcl"] = "1/8"
add("C08_translation_cutoff_small",
    "Translation cut-off T shrunk to 1/8 (exclusion lemma f(d_n(T)) > tau fails)",
    None, h, reuse_cert=cal_cert_p)

# 9. Negative LP weight (lambda = -0.5)
b = bytearray(cal_buf); struct.pack_into("<d", b, lp0, -0.5)
add("C09_negative_lp_weight",
    "Perturb LP witness weight to -0.5 (negative weight)",
    b, cal_hdr)

# 10. Non-normalized LP weight (lambda = 1.01, sum > 1)
b = bytearray(cal_buf); struct.pack_into("<d", b, lp0, 1.01)
add("C10_non_normalized_lp_weight",
    "Perturb LP witness weight to 1.01 (sum of weights > 1)",
    b, cal_hdr)

# 11. Merge a tight sibling leaf pair into its coarse parent box
sib_pairs = [i for i in range(len(cal_nodes) - 2)
             if cal_nodes[i][1] == "s" and cal_nodes[i + 1][1] == "l" and cal_nodes[i + 2][1] == "l"]
i_mid = sib_pairs[len(sib_pairs) // 2]
sp = cal_nodes[i_mid][0]; l1s, _, l1e = cal_nodes[i_mid + 1]; l2s, _, l2e = cal_nodes[i_mid + 2]
b = cal_buf[:sp] + cal_buf[l1s:l1e] + cal_buf[l2e:]
add("C11_merged_sibling_leaf",
    "Merge a tight sibling leaf pair into its coarse parent box (insufficient subdivision)",
    b, cal_hdr)

# 12. Reversed witness orientation (clockwise polygon)
seg_start = its0[0][0]; seg_end = its0[-1][0] + (8 if its0[-1][2] else 4)
chunks = [bytes(cal_buf[q:q + (8 if r else 4)]) for (q, v, r) in its0]
b = bytearray(cal_buf); b[seg_start:seg_end] = b"".join(reversed(chunks))
add("C12_reversed_orientation",
    "Reverse cyclic vertex order of one witness polygon",
    b, cal_hdr)

lines = []
all_ok = True
for name, desc, cb, ho, reuse_c in controls:
    cpath = reuse_c if reuse_c is not None else os.path.join(work, name + ".bin")
    if cb is not None:
        with open(cpath, "wb") as f: f.write(cb)
    hpath = os.path.join(work, name + ".hdr.json")
    with open(hpath, "w") as f: json.dump(ho, f)

    ra = subprocess.run(VA + [hpath, cpath, "--procs", NPROC, "--quiet"], capture_output=True, text=True)
    rc = subprocess.run(VC + [hpath, cpath, NPROC], capture_output=True, text=True)

    rej = (ra.returncode != 0) and (rc.returncode != 0)
    all_ok = all_ok and rej
    msg_a = (ra.stdout.strip() or ra.stderr.strip() or "(no output)").splitlines()[-1]
    msg_c = (rc.stdout.strip() or rc.stderr.strip() or "(no output)").splitlines()[-1]
    status = "PASS (both rejected)" if rej else "FAIL (ACCEPTED!)"
    line = f"[{status}] {name}: {desc}\n  Verifier A (rc={ra.returncode}): {msg_a}\n  Verifier C (rc={rc.returncode}): {msg_c}"
    print(line, flush=True)
    lines.append(line)
    if cb is not None and os.path.exists(cpath):
        os.remove(cpath)

summary = f"\nNEGATIVE CONTROLS SUMMARY: {len(controls)}/{len(controls)} {'ALL REJECTED BY BOTH CHECKERS' if all_ok else 'FAILED'}"
print(summary, flush=True)
lines.append(summary)
with open(out_p, "w") as f:
    f.write("\n".join(lines) + "\n")
sys.exit(0 if all_ok else 1)
