#!/bin/bash
# V2-24's pilot on a Linux machine: bash run_pilot.sh PARALLEL (amendment A1: lr x entropy, pilot seeds 101-104)
cd ~/mindlab/brain_v2/V224; PY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output/pilot
{ for s in 101 102 103 104; do for lr in 0.0003 0.001; do for e in 0.01 0.03; do echo "$lr $e $s"; done; done; done; } | \
  xargs -P $1 -L 1 bash -c '$0 v224.py pilot "$1" "$2" "$3" > output/pilot/run_$1_$2_$3.out 2>&1' $PY
echo "pilot finished $(date '+%F %T')" >> output/pilot/done.log
