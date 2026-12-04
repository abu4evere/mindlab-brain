#!/bin/bash
# V2-9 pilot (pilot brains, never test brains): 500k steps in H for seeds 1-4; FREE decides the gate; STRESS-D/S only
# measure the realised dose for the dose rule (fixed in amendment.md before any study data). usage: run_pilot.sh ARM SEED
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
if [ "$arm" != FROZEN ]; then
  [ -f output/net_${arm}_${s}_pilot.npz ] || $PY v29.py train $arm $s 500000 pilot > output/ptrain_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
fi
$PY v29.py testH $arm $s _pilot pilot >> output/ptest_${arm}_${s}.out 2>&1 || echo "FAILED testH $arm $s"
if [ "$arm" == FREE ]; then
  $PY v29.py testH $arm $s _snap250k pilot >> output/ptest_${arm}_${s}.out 2>&1 || echo "FAILED snap $arm $s"
  $PY v29.py battery $arm $s _pilot >> output/ptest_${arm}_${s}.out 2>&1 || echo "FAILED battery $arm $s"
fi
[ "$arm" == FROZEN ] && { $PY v29.py battery FROZEN $s >> output/ptest_${arm}_${s}.out 2>&1 || echo "FAILED battery FROZEN $s"; }
echo "done $arm $s"
