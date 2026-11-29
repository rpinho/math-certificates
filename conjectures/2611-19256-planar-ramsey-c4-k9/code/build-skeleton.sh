#!/bin/sh
set -eu
export TMPDIR="$PWD/scratch/tmp"
nauty=scratch/nauty2_9_3
nice -n 10 clang -O3 -DMAXN=WORDSIZE -DWORDSIZE=32 -DOUTPROC=skeleton_output \
    -DPRUNE=skeleton_prune -DSUMMARY=skeleton_total -I "$nauty" \
    skeleton.c "$nauty/geng.c" "$nauty/planarity.c" "$nauty/gtoolsW.o" \
    "$nauty/nautyW1.o" "$nauty/nautilW1.o" "$nauty/naugraphW1.o" \
    "$nauty/schreierW.o" "$nauty/naurng.o" -o scratch/skeleton
