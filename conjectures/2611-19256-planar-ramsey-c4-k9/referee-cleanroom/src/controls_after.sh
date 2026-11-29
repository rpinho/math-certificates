#!/bin/bash
# controls run after the order-26 search (<= 3 concurrent processes, nice 10)
set -u
cd /Users/ricardo/dev/open-science/math_wave_1030/c4clean
export LC_ALL=C
NA=build/nauty2_9_3
t0=$(date +%s)
# (a) DMP re-test of every order-23 nonplanar reject, and the uniform order-26 sample
python3 -I src/np_sample.py 150000 cat/NP_26_8_sample150k.g6 $(for s in 0 1 2; do echo cat/RES_26_8_3_$s $(grep -o "nonplanar=[0-9]*" logs/glue_26_8_3_$s.log | cut -d= -f2); done) > logs/np26_sample.json
split -l 50000 cat/NP_26_8_sample150k.g6 tmp/s26_
for f in tmp/s26_*; do nice -n 10 python3 -I src/checker.py dmp $f > $f.json & done; wait
nice -n 10 python3 -I src/checker.py dmp cat/NP_23_7.g6 > logs/dmp_np23.json &
nice -n 10 python3 -I src/checker.py dmp cat/NP_19_6.g6 100000 > logs/dmp_np19_sample.json &
nice -n 10 python3 -I src/checker.py dmp cat/NP_18_6.g6 100000 > logs/dmp_np18_sample.json &
wait
cat tmp/s26_*.json > logs/dmp_np26_sample.json
# (b) DMP on accepted catalogs (other direction): every graph in P(22,7), P(19,6), P(18,6) sample
nice -n 10 python3 -I src/checker.py dmp cat/P_22_7.g6 > logs/dmp_P22_7.json &
nice -n 10 python3 -I src/checker.py dmp cat/P_19_6.g6 > logs/dmp_P19_6.json &
nice -n 10 python3 -I src/checker.py dmp cat/P_18_6.g6 100000 > logs/dmp_P18_6_sample.json &
wait
echo "controls_a_b wall $(( $(date +%s)-t0 ))"
