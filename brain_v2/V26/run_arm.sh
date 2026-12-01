#!/bin/bash
# V2-6: one arm-seed = the fine-tuning (1M walker steps), then its tests: the trained copy on CW2's test lands and the
# unseen lands, the 250k and 500k snapshots on the test lands; SIGNAL also as SIGNAL-OFF.  usage: run_arm.sh ARM SEED
# Never edit this file while jobs run (bash reads a script as it runs).
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
[ -f output/net_${arm}_${s}.npz ] || $PY v26.py train $arm $s 1000000 >> output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
[ -f output/net_${arm}_${s}.npz ] || { echo "FAILED no trained copy $arm $s"; exit 1; }
tarms="$arm"; [ "$arm" == SIGNAL ] && tarms="SIGNAL SIGNAL-OFF"
for t in $tarms; do
  for L in test unseen; do $PY v26.py test $t $s $L end >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED test $t $s $L"; done
  for c in 250k 500k; do $PY v26.py test $t $s test $c >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED test $t $s $c"; done
done
echo "done $arm $s"
