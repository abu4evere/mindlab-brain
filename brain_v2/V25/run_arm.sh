#!/bin/bash
# V2-5: one arm-seed = the childhood (the RMS recipe, 4M steps), then its CW2 tests (kept copy; CHILD-GOAL also both
# ablations; snapshots for CHILD-GOAL and CHILD-NOGOAL), the home lands and the Bob Profile.  usage: run_arm.sh ARM SEED
# Never edit this file while jobs run (bash reads a script as it runs).
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output bp_output
[ -f output/old_${arm}_CS_${s}.npz ] || $PY v25.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
[ -f output/old_${arm}_CS_${s}.npz ] || { echo "FAILED no kept copy $arm $s"; exit 1; }
tarms="$arm"; [ "$arm" == CHILD-GOAL ] && tarms="CHILD-GOAL ABLATE-ALL ABLATE-PLACE"
for t in $tarms; do $PY v25.py test $t $s >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED test $t $s"; done
if [ "$arm" != CHILD-SHAM ]; then
  for c in 1000k 2000k 2400k 3000k end; do $PY v25.py test $arm $s $c >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED test $arm $s $c"; done
fi
$PY v25.py home $arm $s >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED home $arm $s"
for t in L2 R2 R5d M2 M2e G2 A2 A5s; do [ -f bp_output/${t}_${arm}_${s}.json ] || $PY v25.py bp $t $arm $s >> output/tests_${arm}_${s}.out 2>&1 || echo "FAILED bp $t $arm $s"; done
echo "done $arm $s"
