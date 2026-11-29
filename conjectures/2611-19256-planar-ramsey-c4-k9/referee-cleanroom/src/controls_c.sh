#!/bin/bash
# (c) gluing vs direct at alpha<=6, order 16 (largest direct catalog we can afford);
# (d) sanity check of Dowden's bound at small orders without using it (plain geng -f + planarg)
set -u
cd /Users/ricardo/dev/open-science/math_wave_1030/c4clean
export LC_ALL=C
NA=build/nauty2_9_3; t0=$(date +%s)
cp cat/P_16_6.g6 tmp/P_16_6.bak 2>/dev/null || true
src/pipeline.sh direct 16 6
src/pipeline.sh glue 16 6 | grep "^glue P"
cmp cat/P_16_6.g6 cat/D_16_6.g6 && echo "CONTROL k6n16: glue == direct ($(wc -l < cat/D_16_6.g6 | tr -d ' ') graphs)" || echo "CONTROL k6n16: DIFFER"
for n in 4 5 6 7 8 9 10 11 12; do
  mx=$($NA/geng -fq $n | $NA/planarg -q | python3 -I -c "
import sys
best=0
for l in sys.stdin:
    s=l.strip(); n=ord(s[0])-63; e=sum(bin(ord(c)-63).count('1') for c in s[1:]); best=max(best,e)
print(best)")
  echo "dowden n=$n max_edges_planar_C4free=$mx bound=$(( 15*(n-2)/7 ))"
done
echo "controls_c wall $(( $(date +%s)-t0 ))"
