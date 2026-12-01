#!/bin/sh
# my checker on the perturbations (run after the main run)
PY="${PY:-python3}"
for p in P1_raise_a20_10 P2_bound_3.590624 P4_R_167_100; do nice -n 10 $PY -I check_c47u.py perturb/$p.json --only C3 --workers 1 > perturb/mine_$p.log 2>&1; done
nice -n 10 $PY -I check_c47u.py perturb/P3_c_times_0.9999.json --only C1,C2,C3 --workers 5 > perturb/mine_P3_c_times_0.9999.log 2>&1
nice -n 10 $PY -I check_c47u.py perturb/P6_a60_0_negative.json --only C1 --workers 5 > perturb/mine_P6_a60_0_negative.log 2>&1

