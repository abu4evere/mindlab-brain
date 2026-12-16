#!/bin/bash
# V2-28 pilot: inter-meal interval -> delays, then the sickness size H at D_long
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash run_v228.sh 4 jobs_pilot1.txt
$HOME/venv/bin/python v228.py choose1 > output/pilot_choose1.out 2>&1
bash run_v228.sh 12 jobs_pilot2.txt
$HOME/venv/bin/python v228.py choose2 > output/pilot_choose2.out 2>&1
echo "pilot finished $(date "+%F %T")" >> output/pilot_done.txt
