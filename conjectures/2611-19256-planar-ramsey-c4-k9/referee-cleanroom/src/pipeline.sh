#!/bin/bash
# pipeline.sh -- build catalogs P(n,k) = {planar, C4-free, alpha<=k, n vertices}
# canonical graph6 (nauty labelg), sorted (LC_ALL=C), one per line.
#   direct n k   : nauty geng -f with my PRUNE hook (src/prune_geng.c)
#   glue   n k   : union over d=0..3 of bin/glue n k d < P(n-1-d,k-1)  (src/glue.c)
set -euo pipefail
export LC_ALL=C
ROOT=/Users/ricardo/dev/open-science/math_wave_1030/c4clean
B=$ROOT/bin; NA=$ROOT/build/nauty2_9_3; CAT=$ROOT/cat; LOG=$ROOT/logs; TMP=$ROOT/tmp
mkdir -p $CAT $LOG $TMP
canon() { nice -n 10 $NA/labelg -q | sort -u -S 1G -T $TMP; }
record() { # name cmd exit wall
  printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" >> $LOG/runs.tsv; }
direct() {
  local n=$1 k=$2; local out=$CAT/D_${n}_${k}.g6 t0=$(date +%s)
  C4K=$k nice -n 10 $B/gengc4 -f -q $n | canon > $out
  record "direct_${n}_${k}" "C4K=$k gengc4 -f -q $n | labelg -q | sort -u" 0 $(( $(date +%s)-t0 ))
  echo "direct P($n,$k) = $(wc -l < $out)"
}
glue() {
  local n=$1 k=$2; local out=$CAT/P_${n}_${k}.g6 t0=$(date +%s) km=$((k-1))
  local parts=()
  for d in 0 1 2 3; do
    local m=$((n-1-d)); local src=$CAT/P_${m}_${km}.g6
    [ $m -lt 0 ] && continue
    [ -f $src ] || { echo "missing $src" >&2; exit 1; }
    local cnt=$(wc -l < $src | tr -d ' ')
    if [ "$cnt" = 0 ]; then continue; fi
    # split into 3 chunks by line, run 3 bounded workers
    rm -f $TMP/in_${n}_${k}_${d}_* $TMP/out_${n}_${k}_${d}_* $TMP/np_${n}_${k}_${d}_*
    awk -v p=$TMP/in_${n}_${k}_${d}_ '{print > (p (NR%3))}' $src
    for f in $TMP/in_${n}_${k}_${d}_*; do
      s=${f##*_}
      ( nice -n 10 $B/glue $n $k $d ${NPMODE:+$TMP/np_${n}_${k}_${d}_$s} ${NPRES:-} ${NPRES:+$d$s} < $f > $TMP/out_${n}_${k}_${d}_$s 2> $LOG/glue_${n}_${k}_${d}_$s.log ) &
    done
    wait
    cat $LOG/glue_${n}_${k}_${d}_*.log
    parts+=($TMP/out_${n}_${k}_${d}_*)
  done
  if [ ${#parts[@]} -gt 0 ]; then cat "${parts[@]}" | canon > $out; else : > $out; fi
  cat $TMP/np_${n}_${k}_*_* 2>/dev/null > $CAT/NP_${n}_${k}.g6 || : > $CAT/NP_${n}_${k}.g6
  if [ -n "${NPRES:-}" ]; then for f in $TMP/np_${n}_${k}_*_*; do cp $f $CAT/RES_${f##*/np_}; done; fi
  rm -f $TMP/in_${n}_${k}_* $TMP/out_${n}_${k}_* $TMP/np_${n}_${k}_*
  record "glue_${n}_${k}" "glue $n $k d=0..3 < P(n-1-d,$km)" 0 $(( $(date +%s)-t0 ))
  echo "glue P($n,$k) = $(wc -l < $out)  nonplanar-rejects(labelled) = $(wc -l < $CAT/NP_${n}_${k}.g6)"
}
"$@"
