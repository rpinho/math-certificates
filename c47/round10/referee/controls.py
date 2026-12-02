"""Check the mass and rectangle perturbations against the actual rational data."""
import json
from fractions import Fraction as F
from pathlib import Path
from referee_check import integer, require, scale, union_area

path = Path("../c47r10/certificates_1130/c47_3537atoms_1.7070088508278.json")
data = json.loads(path.read_bytes())
baseline = json.loads(Path("weill_baseline.json").read_bytes())
measure = data["measure"]
points = [tuple(map(F,p)) for p in measure["pts"]]
original = [tuple(map(F,p)) for p in baseline["measure"]["pts"]]
equal_mass = sum(m == n for (_,_,m), (_,_,n) in zip(points, original, strict=True))
moved = sum((x,y) != (u,v) for (x,y,_), (u,v,_) in zip(points, original, strict=True))

# A different enumeration of periodic images for the tightest witness. For each
# representative, independently count the integer shifts in each closed interval.
from math import ceil, floor
tight_row = 15593
row = data["witnesses"][tight_row]
left,right,bottom,top = map(F,row["box"])
px,py = F(measure["Px"]),F(measure["Py"])
def shifts(lo,hi,coord,period):
    return max(0, floor((hi-coord)/period) - ceil((lo-coord)/period) + 1)

mass = sum(m*shifts(left,right,x,px)*shifts(bottom,top,y,py) for x,y,m in points)
square_area = 4*F(row["radius"])**2
slack = mass-square_area
reduced_slack = mass*(1-F(1,10**9))-square_area
result = json.loads(Path("candidate_result.json").read_bytes())
require(slack == F(result["min_slack"]) > 0 > reduced_slack, "mass control")

rects = [tuple(map(F,w["rectangle"])) for w in data["witnesses"]]
D = scale(v for box in rects for v in box)
omit = 21369
kept = [tuple(integer(v,D) for v in box) for i,box in enumerate(rects) if i != omit]
reduced_q = F(union_area(kept),D*D)/sum(m for _,_,m in points)
require(reduced_q < F("1.7070088508278"), "rectangle removal control")
print(json.dumps(dict(witness_row_zero_based=tight_row, full_slack=slack,
                      scaled_mass_slack=reduced_slack, omitted_row_zero_based=omit,
                      count_after_omission=len(kept), reduced_ratio=reduced_q,
                      equal_indexed_masses=equal_mass, moved_indexed_positions=moved,
                      changed_periods=sum(F(measure[k]) != F(baseline["measure"][k])
                                          for k in ("Px","Py"))), default=str, indent=2))
