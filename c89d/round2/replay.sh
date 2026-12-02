#!/bin/sh
# macOS. Use a new work directory on each invocation.
set -eu
current=$(ps -o nice= -p $$ | tr -d ' ')
if [ "$current" -lt 10 ]; then exec nice -n "$((10-current))" "$0" "$@"; fi
if [ "$current" -ne 10 ]; then echo "Start from nice 10 or lower." >&2; exit 1; fi
export LC_ALL=C OMP_NUM_THREADS=7 OMP_DYNAMIC=FALSE
packet=$(cd "$(dirname "$0")" && pwd)
upstream=$(cd "${1:?path to Demirbas checkout}" && pwd)
workdir=${2:?new work directory}
mkdir "$workdir"
cd "$workdir"
mkdir -p referee/src referee/dl/dem referee/out c89d_r2/cert c89d_r1/cert validation
cp "$packet"/referee/src/* referee/src/
ln -s "$packet/cert/construction_c89d_r2.json" c89d_r2/cert/
ln -s "$packet/cert/construction_c89d_r1_final.json" c89d_r1/cert/
ln -s "$upstream/construction.json" referee/dl/dem/
test "$(git -C "$upstream" rev-parse HEAD)" = 96c3554b6814bbf17e08622dfa592dd310fefcc8
for item in '17d22c005f65ff21cc906dbc4f6e240c9c61e73d0e7beb67975e4e98d9b2dd6d  c89d_r2/cert/construction_c89d_r2.json' '440f671069e75dfd41b4d245fdd89bf3a625c5f9d189c02332cf9fb24ab29b46  referee/dl/dem/construction.json'; do
  echo "$item" | shasum -a 256 -c -
done
test "$(shasum -a 256 "$upstream/counter_b/wclq.c" | cut -c1-64)" = 856e47aa04ee4050bcca90ca51e5222ba4df2d8a5a811675410c81157f59b67a
py=${PYTHON:-python3}
cc -O3 -march=native -o referee/src/k7count referee/src/k7count.c -lpthread
gcc-16 -O3 -mcpu=native -fopenmp "$upstream/counter_b/wclq.c" -o wclq
clang++ -O3 -std=c++17 "$packet/producer/walsh_verify.cpp" -o walsh
"$py" -I referee/src/build_tables.py > validation/tables.json
"$py" -I -c 'import json; d=json.load(open("validation/tables.json"))["candidate"]; assert (d["entries_compared"],d["mismatches_rule_vs_red_density"],d["mismatches_rule_vs_integer_labels"])==(1024,0,0)'
"$py" -I -c 'import json; from fractions import Fraction as F; q=map(F,json.load(open("c89d_r2/cert/construction_c89d_r2.json"))["red_density"]); print(*[int(v) if v in (0,1) else 2 for v in q])' > types.raw
timed() {
  tag=$1
  shift
  date -u "+%FT%TZ starting $tag"
  /usr/bin/time -l "$@" > "validation/$tag.stdout" 2> "validation/$tag.time"
}
for name in r1 dem cand; do
  for color in blue red; do
    tag=${name}_${color}
    timed "$tag" referee/src/k7count "referee/work/$tag.txt" 7
    cp "validation/$tag.stdout" "referee/out/$tag.json"
  done
  "$py" -I referee/src/evaluate.py "$name" > "validation/${name}_value.json"
done
timed walsh ./walsh types.raw
for color in blue red; do
  timed "B_$color" ./wclq "referee/work/cand_$color.txt" 7 "validation/B_$color.wclq"
done
"$py" -I "$packet/compare.py" . "$packet" > validation/comparison.json
