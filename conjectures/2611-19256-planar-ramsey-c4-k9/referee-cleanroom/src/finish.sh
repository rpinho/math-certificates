#!/bin/bash
# after P(22,7): order 23 (all nonplanar rejects kept), then order 26 (reservoir 100k per worker)
cd /Users/ricardo/dev/open-science/math_wave_1030/c4clean
NPMODE=1 src/pipeline.sh glue 23 7 | grep "^glue P"
if [ "$(wc -l < cat/P_23_7.g6 | tr -d ' ')" = 0 ]; then for n in 24 25; do : > cat/P_${n}_7.g6; done; else echo "P(23,7) nonempty -- stop"; exit 1; fi
NPMODE=1 NPRES=100000 src/pipeline.sh glue 26 8 | grep "^glue P"
