#!/bin/sh
set -eu
mkdir -p scratch/tmp logs
export TMPDIR="$PWD/scratch/tmp"
if [ ! -d scratch/plantri58 ]; then
    curl -fLsS https://users.cecs.anu.edu.au/~bdm/plantri/plantri58.tar.gz -o scratch/plantri58.tar.gz
    tar -xzf scratch/plantri58.tar.gz -C scratch
fi
if [ ! -d scratch/nauty2_9_3 ]; then
    curl -fLsS https://pallini.di.uniroma1.it/nauty2_9_3.tar.gz -o scratch/nauty2_9_3.tar.gz
    tar -xzf scratch/nauty2_9_3.tar.gz -C scratch
fi
(
    cd scratch/nauty2_9_3
    nice -n 10 ./configure
    nice -n 10 make -j2 geng planarg
)
nice -n 10 clang -O3 -o scratch/plantri58/plantri scratch/plantri58/plantri.c
for program in scan collect embedded_faces; do
    nice -n 10 clang -O3 "$program.c" -o "scratch/$program"
done
sh build-glue.sh
sh build-verify-glue.sh
sh build-mutate.sh
sh build-skeleton.sh
sh build-enumerate.sh
