#!/bin/bash
# V2-13 main runs (record signal): one job = ARM SEED: train 1M steps in the PN world (not FROZEN), then PN tests (and the 250k/500k
# snapshots) and V2-7's R2 + BARE battery at home. SHAM-LP waits for its source's lpseq file (seed s+1's LP run).
# Never edit this file while jobs run.  usage: run_main.sh ARM SEED
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
if [ "$arm" == SHAM-LP ]; then
  t=$(( s % 16 + 1 ))
  until [ -f output/lpseq_LP_${t}.npz ]; do sleep 60; done
fi
if [ "$arm" != FROZEN ]; then
  [ -f output/net_${arm}_${s}.npz ] || $PY v213.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
fi
$PY v213.py testPN $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED testPN $arm $s"
if [ "$arm" != FROZEN ]; then
  for t in _snap250k _snap500k; do $PY v213.py testPN $arm $s $t >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED testPN $arm $s $t"; done
fi
$PY v213.py battery $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED battery $arm $s"
echo "done $arm $s"
