#!/bin/bash
# Run from the packet root with the path to Weill's pinned data checkout.
set -eu
packet=$(pwd -P)
weill=$(cd "$1" && pwd -P)
output="$packet/release_validation"
cert=c47_3537atoms_1.7070088508278.json
python_bin=${PYTHON:-python3}
layout=$(mktemp -d "$output/referee17.XXXXXX")
mkdir -p "$layout/run" "$layout/c47r10"
ln -s "$packet/certificates" "$layout/c47r10/certificates_1130"
ln -s "$weill/c47_3537atoms_1.7069150840375.json" "$layout/run/weill_baseline.json"
ln -s "$output/referee17_candidate.json" "$layout/run/candidate_result.json"
cleanup() {
  unlink "$layout/run/candidate_result.json"
  unlink "$layout/run/weill_baseline.json"
  unlink "$layout/c47r10/certificates_1130"
  rmdir "$layout/run" "$layout/c47r10" "$layout"
}
trap cleanup EXIT
run() {
  local name=$1 status=0
  shift
  /usr/bin/time -l nice -n 10 "$python_bin" "$@" > "$output/referee17_$name.json" 2> "$output/referee17_$name.time.log" || status=$?
  echo "$status" > "$output/referee17_$name.exit"
  if [ "$status" -ne 0 ]; then return "$status"; fi
  cmp "$output/referee17_$name.json" "$packet/referee/${name}_result.json"
}
run baseline -IB referee/referee_check.py baseline "$weill/c47_3537atoms_1.7069150840375.json" "$weill/finite.json"
run candidate -IB referee/referee_check.py candidate "certificates/$cert" certificates/finite_pinho.json
cd "$layout/run"
run controls -B "$packet/referee/controls.py"
