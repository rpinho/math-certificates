#!/bin/sh
# layer.sh OUT D K SRC : reconstruct order |SRC|+D+1, cap K, min-degree branch D
NA=vendor/nauty2_9_3
out=$1; d=$2; k=$3; src=$4
mkdir -p tmp
nice -n 10 bin/rglue_e $d $k < $src 2>>logs/$out.log | $NA/planarg -q | $NA/labelg -q | LC_ALL=C sort -u -T tmp > cat/$out.g6
echo "$out d=$d k=$k src=$src distinct=$(wc -l < cat/$out.g6)" >> logs/$out.log
tail -2 logs/$out.log
