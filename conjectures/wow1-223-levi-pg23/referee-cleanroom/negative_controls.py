#!/usr/bin/env python3
"""Negative controls: corrupted copies of the certificate must NOT get "VERDICT: COUNTEREXAMPLE".

Each mutant is written to a temporary directory and checker.py is run on it in a subprocess. Expected: exit 1
and no COUNTEREXAMPLE line, with the failing checks named. The unmodified certificate must still pass.
Standard library only.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT = HERE.parent / 'certificate'
EDGES = (CERT / 'levi-pg23.edges').read_text().splitlines()
WIT = json.loads((CERT / 'levi-pg23.witness.json').read_text())


def run(edges_lines, witness):
    with tempfile.TemporaryDirectory() as d:
        e, w = Path(d) / 'levi-pg23.edges', Path(d) / 'levi-pg23.witness.json'
        e.write_text('\n'.join(edges_lines) + '\n')
        w.write_text(json.dumps(witness))
        r = subprocess.run([sys.executable, '-IB', str(HERE / 'checker.py'), '--edges', str(e), '--witness', str(w)],
                           capture_output=True, text=True)
    fails = [l.split(':', 1)[0][6:] for l in r.stdout.splitlines() if l.startswith('CHECK ') and ': FAIL' in l]
    return r.returncode, 'VERDICT: COUNTEREXAMPLE' in r.stdout, fails


def two_switch(lines):
    """Replace edges (a,b),(c,d) by (a,d),(c,b): stays bipartite and 4-regular, breaks the plane."""
    E = [tuple(map(int, l.split())) for l in lines]
    S = set(E)
    for i, (a, b) in enumerate(E):
        for j, (c, d) in enumerate(E):
            if a != c and b != d and (a, d) not in S and (c, b) not in S:
                F = list(E)
                F[i], F[j] = (a, d), (c, b)
                return [f'{u} {v}' for u, v in F]
    raise SystemExit('no 2-switch')


def main():
    mutants = {
        'unmodified certificate (must PASS)': (EDGES, WIT),
        'one edge deleted': (EDGES[1:], WIT),
        'one edge rewired (0 14 -> 0 13)': (['0 13' if l == '0 14' else l for l in EDGES], WIT),
        '2-switch (bipartite, 4-regular, not a plane)': (two_switch(EDGES), WIT),
        'duplicate edge added': (EDGES + [EDGES[0]], WIT),
        'independent set with an adjacent pair': (EDGES, {**WIT, 'independent_set': list(range(12)) + [13]}),
        'matching with a non-edge': (EDGES, {**WIT, 'perfect_matching': [[0, 13]] + WIT['perfect_matching'][1:]}),
    }
    ok_all = True
    for name, (e, w) in mutants.items():
        rc, verdict, fails = run(e, w)
        expect_pass = name.startswith('unmodified')
        ok = (rc == 0 and verdict) if expect_pass else (rc == 1 and not verdict)
        ok_all &= ok
        print(f"{'OK  ' if ok else 'BAD '} {name}: exit {rc}, counterexample verdict {verdict}; failed checks: {fails}")
    print('NEGATIVE CONTROLS: ' + ('PASS' if ok_all else 'FAIL'))
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
