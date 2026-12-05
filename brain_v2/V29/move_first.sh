#!/bin/bash
# Keep the first runs of the repeated jobs (amendment A1) in output/first_run/.
cd "$(dirname "$0")/output"; mkdir -p first_run/tests
while read arm s rest; do
  for f in net_${arm}_${s}.npz gate_${arm}_${s}.npz trainlog_${arm}_${s}.json snap250k_${arm}_${s}.npz snap500k_${arm}_${s}.npz \
           H_${arm}_${s}.jsonl H_${arm}_${s}_snap250k.jsonl H_${arm}_${s}_snap500k.jsonl kl_${arm}_${s}.json \
           train_${arm}_${s}.out test_${arm}_${s}.out; do [ -f $f ] && mv $f first_run/; done
  [ -f tests/RMW_${arm}_${s}.json ] && mv tests/RMW_${arm}_${s}.json first_run/tests/
done < ../jobs_redo.txt
echo moved $(ls first_run | wc -l)
