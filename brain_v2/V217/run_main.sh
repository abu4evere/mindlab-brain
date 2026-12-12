#!/bin/bash
# V2-17 main runs (only after the gate passed): one job = ARM SEED. Train 1M steps, tests (W arms: W, AO, WO and the
# snapshots on W; U arms: U), then the home battery with the memory on. Never edit while jobs run.
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
log=output/job_${arm}_${s}.out
[ -f output/net_${arm}_${s}.npz ] || $PY v217.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
if [[ $arm == *-U ]]; then
  $PY v217.py test $arm $s U >> $log 2>&1 || echo "FAILED test U $arm $s"
else
  for w in W AO WO; do $PY v217.py test $arm $s $w >> $log 2>&1 || echo "FAILED test $w $arm $s"; done
  for t in _snap250k _snap500k _snap750k; do $PY v217.py test $arm $s W $t >> $log 2>&1 || echo "FAILED test W $arm $s $t"; done
fi
$PY v217.py battery $arm $s >> $log 2>&1 || echo "FAILED battery $arm $s"
echo "done $arm $s"
