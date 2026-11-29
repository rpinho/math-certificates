#!/bin/sh
set -eu
export TMPDIR="$PWD/scratch/tmp"
nauty=scratch/nauty2_9_3
nice -n 10 clang -O3 -DMAXN=WORDSIZE -DWORDSIZE=32 -I "$nauty" \
    verify_glue.c "$nauty/planarity.c" "$nauty/gtoolsW.o" \
    "$nauty/nautyW1.o" "$nauty/nautilW1.o" "$nauty/naugraphW1.o" \
    "$nauty/schreierW.o" "$nauty/naurng.o" -o scratch/verify-glue
