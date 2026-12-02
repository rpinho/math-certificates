"""Exact decimal comparisons and display prefixes for README.md and the PR text (standard library only)."""
import json
from fractions import Fraction as F
from pathlib import Path
here = Path(__file__).parent
q = F(json.loads((here / 'release_validation/exact.json').read_text())['ratio'])
f = F(json.loads((here / 'release_validation/finite.json').read_text())['finite_ratio_lower_bound'])
claim = F('1.7070088508278')
assert f > claim and q > f
# printed-value margins, exact decimal subtraction
margins = {'Weill [Wei2026]': ('1.7069150840375', '0.0000937667903'),
           'Roehrig [R2026d]': ('1.7061645367065', '0.0008443141213'),
           'round 9 [Pinho2026b]': ('1.7055913150', '0.0014175358278')}
for k, (v, m) in margins.items():
    assert claim - F(v) == F(m), k
# downward decimal prefixes
assert F('1.707008850827872') <= q < F('1.707008850827872') + F(1, 10**15)
assert F('1.70700885082780') <= f < F('1.70700885082780') + F(1, 10**14)
# periodic gains split at the second completion round (sources/intermediate-history.json)
h = [F(s['ratio']) for s in json.loads((here / 'sources/intermediate-history.json').read_text())['steps']]
assert h[-1] == q
g1, g2 = h[2] - h[0], q - h[2]
assert F('6.35e-5') <= g1 < F('6.45e-5') and F('2.95e-5') <= g2 < F('3.05e-5')
assert F('9.37e-5') <= q - h[0] < F('9.38e-5')
print(json.dumps({'margins': {k: m for k, (v, m) in margins.items()}, 'q_prefix': '1.707008850827872',
                  'finite_prefix': '1.70700885082780', 'completion_gain': float(g1),
                  'reoptimisation_gain': float(g2), 'periodic_gain_over_Weill': float(q - h[0]),
                  'result': 'PASS'}, indent=1))
