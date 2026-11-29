#!/bin/sh
set -eu
export TMPDIR="$PWD/scratch/tmp"
nauty=scratch/nauty2_9_3
for mode in full prune; do
    opts=
    if [ "$mode" = prune ]; then opts=-DPRUNE=prune_nonplanar; fi
    nice -n 10 clang -O3 -DMAXN=WORDSIZE -DWORDSIZE=32 -DOUTPROC=examine -DSUMMARY=totals $opts \
        -I "$nauty" enumerate.c "$nauty/geng.c" "$nauty/planarity.c" \
        "$nauty/gtoolsW.o" "$nauty/nautyW1.o" "$nauty/nautilW1.o" \
        "$nauty/naugraphW1.o" "$nauty/schreierW.o" "$nauty/naurng.o" \
        -o "scratch/enumerate-$mode"
done
