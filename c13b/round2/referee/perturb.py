#!/usr/bin/env python3
"""Make perturbed copies of the certificate for rejection tests (referee's own code).
usage: perturb.py HDR CERT OUTDIR"""
import sys, json, os, mmap
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import referee_check as rc

hdr = json.load(open(sys.argv[1])); cert = sys.argv[2]; out = sys.argv[3]
rc.setup(hdr)
fh = open(cert, 'rb'); buf = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
# P1: drop one Taylor leaf (leaf number 1,000,000 in preorder): delete its node byte and payload
target = 1000000; seen = 0; span = None
for ch in rc.walk(buf, rc.S['NP']):
    for kind, pos, bx in ch:
        seen += 1
        if seen == target:
            span = (pos - 1, rc.skip_payload(buf, pos))
    if span:
        break
with open(os.path.join(out, 'cert_drop.bin'), 'wb') as f:
    f.write(buf[:span[0]]); f.write(buf[span[1]:])
print('P1 dropped leaf #%d bytes [%d,%d)' % (target, span[0], span[1]))
# P2: tau raised to 0.8368
h = json.loads(json.dumps(hdr)); h['tau'] = '523/625'
json.dump(h, open(os.path.join(out, 'hdr_tau08368.json'), 'w'))
# P3: B9 rotation domain shrunk to [0, 89/128] < 2 pi / 9
h = json.loads(json.dumps(hdr)); h['domain'][10] = ['0', '89/128']
json.dump(h, open(os.path.join(out, 'hdr_rot9short.json'), 'w'))
# P4: body B9 replaced by B11
h = json.loads(json.dumps(hdr)); h['bodies'] = [3, 5, 7, 11]
json.dump(h, open(os.path.join(out, 'hdr_body11.json'), 'w'))
print('P2-P4 headers written (89/128 < 2pi/9 is checked by the verifiers)')
