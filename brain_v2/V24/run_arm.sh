#!/bin/bash
# V2-4 main runs: one arm-seed = train 1M steps in B250 with sleep consolidation, then its tests and the Bob Profile.
# NOISE20/NOISE76: build the noisy net, then the home test and the Bob Profile only.  usage: run_arm.sh ARM SEED
# Never edit this file while jobs run (bash reads a script as it runs; V2-3's lesson).
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output bp_output
[ -f output/skip_${arm}_${s} ] && { echo "skipped $arm $s (runs elsewhere)"; exit 0; }
if [[ $arm == NOISE* ]]; then
  [ -f output/net_${arm}_${s}.npz ] || $PY v24.py noise ${arm#NOISE} $s >> output/test_${arm}_${s}.out 2>&1 || { echo "FAILED noise $arm $s"; exit 1; }
  $PY v24.py test H $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED test H $arm $s"
else
  [ -f output/net_${arm}_${s}.npz ] || $PY v24.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
  for k in B H; do for t in "" snap250k snap500k; do $PY v24.py test $k $arm $s $t >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED test $k $arm $s $t"; done; done
fi
for t in L2 R2 R5d M2 M2e G2 A2 A5s; do [ -f bp_output/${t}_${arm}_${s}.json ] || $PY v24.py bp $t $arm $s >> output/test_${arm}_${s}.out 2>&1 || echo "FAILED bp $t $arm $s"; done
echo "done $arm $s"
