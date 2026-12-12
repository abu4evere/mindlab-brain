#!/bin/bash
# V2-16 main runs: one job = ARM SEED. Train 1M steps, then tests (ANTIC: W, AO, WO and the snapshots on W; ANTIC-U: U),
# then the home battery with the memory on. Never edit this file while jobs run.  usage: run_main.sh ARM SEED
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
log=output/job_${arm}_${s}.out
[ -f output/net_${arm}_${s}.npz ] || $PY v216.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
if [ "$arm" = ANTIC-U ]; then
  $PY v216.py test $arm $s U >> $log 2>&1 || echo "FAILED test U $arm $s"
else
  for w in W AO WO; do $PY v216.py test $arm $s $w >> $log 2>&1 || echo "FAILED test $w $arm $s"; done
  for t in _snap250k _snap500k _snap750k; do $PY v216.py test $arm $s W $t >> $log 2>&1 || echo "FAILED test W $arm $s $t"; done
fi
$PY v216.py battery $arm $s >> $log 2>&1 || echo "FAILED battery $arm $s"
echo "done $arm $s"
