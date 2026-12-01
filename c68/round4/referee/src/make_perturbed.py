"""Write perturbed certificates for the controls (exact Fraction edits of the JSON)."""
import json, copy
from fractions import Fraction as F
d = json.load(open("cert/record_0.4519.json"))
def save(name, x):
    json.dump(x, open(f"perturbed/{name}.json", "w"), indent=1)
x = copy.deepcopy(d); c = F(4520, 10000); x["c"] = str(c); x["atoms"][0]["t"] = str(c * c); save("p1_raise_c_4520", x)
x = copy.deepcopy(d); x["c"] = str(F(4520, 10000)); save("p1b_raise_c_keep_t1", x)
x = copy.deepcopy(d); x["atoms"][2]["w"] = str(F(x["atoms"][2]["w"]) * F(99, 100)); save("p2_w2_minus_1pct", x)
x = copy.deepcopy(d); x["atoms"][12]["w"] = str(F(x["atoms"][12]["w"]) * F(999, 1000)); save("p2b_w12_minus_0p1pct", x)
