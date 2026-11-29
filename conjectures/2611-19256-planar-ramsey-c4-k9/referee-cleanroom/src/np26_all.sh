#!/bin/bash
# Exhaustive planarity cross-check at order 26: rerun the order-26 glue keeping every
# nonplanar reject, then re-test all of them with the independent DMP code (3 workers).
cd /Users/ricardo/dev/open-science/math_wave_1030/c4clean
export LC_ALL=C
t0=$(date +%s)
mkdir -p tmp/np26
awk -v p=tmp/np26/in_ '{print > (p (NR%3))}' cat/P_22_7.g6
for s in 0 1 2; do ( nice -n 10 bin/glue 26 8 3 tmp/np26/np_$s < tmp/np26/in_$s > tmp/np26/out_$s 2> logs/np26all_glue_$s.log ) & done; wait
echo "glue rerun wall $(( $(date +%s)-t0 ))"; cat logs/np26all_glue_*.log
cat tmp/np26/out_* | wc -l
for s in 0 1 2; do nice -n 10 python3 -I src/checker.py dmp tmp/np26/np_$s > logs/dmp_np26_all_$s.json & done; wait
cat logs/dmp_np26_all_*.json
echo "np26_all wall $(( $(date +%s)-t0 ))"
