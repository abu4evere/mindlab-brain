#!/bin/bash
# V2-9 main runs: one job = ARM SEED: train 1M steps in H (not FROZEN), then H tests (and the 250k/500k snapshots),
# V2-7's R2 + BARE battery, and KL to BEST. SHAM waits for its source's gate file (seed s+1's STRESS run).
# Never edit this file while jobs run.  usage: run_main.sh ARM SEED
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
if [[ $arm == SHAM-* ]]; then
  src=STRESS-${arm#SHAM-}; t=$(( s % 16 + 1 ))
  until [ -f output/gate_${src}_${t}.npz ]; do sleep 60; done
fi
if [ "$arm" != FROZEN ]; then
  [ -f output/net_${arm}_${s}.npz ] || $PY v29.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
fi
$PY v29.py testH $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED testH $arm $s"
if [ "$arm" != FROZEN ]; then
  for t in _snap250k _snap500k; do $PY v29.py testH $arm $s $t >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED testH $arm $s $t"; done
  $PY v29.py kl $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED kl $arm $s"
fi
$PY v29.py battery $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED battery $arm $s"
echo "done $arm $s"
