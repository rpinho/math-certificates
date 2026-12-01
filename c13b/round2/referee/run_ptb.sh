#!/bin/bash
# Rejection tests on perturbed inputs. Usage: bash run_ptb.sh   (from the job directory)
PY="${PY:-python3}"; K=kir/repo/c13b-lower/verify
declare -a NAMES=(P1_drop P2_tau08368 P3_rot9short P4_body11)
declare -a HDRS=(data/hdr.json data/ptb/hdr_tau08368.json data/ptb/hdr_rot9short.json data/ptb/hdr_body11.json)
declare -a CERTS=(data/ptb/cert_drop.bin data/cert.bin data/cert.bin data/cert.bin)
for i in 0 1 2 3; do
  n=${NAMES[$i]}; h=${HDRS[$i]}; c=${CERTS[$i]}
  nice -n 10 $PY -I referee_check.py $h $c --procs 6 --stop-on-fail > logs/ptb_${n}_referee.log 2>&1; echo "$n referee exit $?" >> logs/ptb_summary.txt
  nice -n 10 $PY -I $K/verify_arb.py $h $c --procs 6 > logs/ptb_${n}_kirarb.log 2>&1 &
  pid=$!; for s in $(seq 1 36); do sleep 5; kill -0 $pid 2>/dev/null || break; done
  if kill -0 $pid 2>/dev/null; then pkill -f "verify_arb.py $h $c"; echo "$n kirarb stopped after 180 s (see log for failures)" >> logs/ptb_summary.txt
  else wait $pid; echo "$n kirarb exit $?" >> logs/ptb_summary.txt; fi
done
nice -n 10 kir/verify_mpfr data/hdr.json data/ptb/cert_drop.bin 6 > logs/ptb_P1_drop_kirmpfr.log 2>&1; echo "P1_drop kirmpfr exit $?" >> logs/ptb_summary.txt
