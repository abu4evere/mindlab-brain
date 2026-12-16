#!/bin/bash
# V2-28b pilot: the sickness size H at D_long (delays reused from V2-28)
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash run_v228b.sh 12 jobs_pilot.txt
$HOME/venv/bin/python v228b.py choose2 > output/pilot_choose2.out 2>&1
echo "pilot finished $(date "+%F %T")" >> output/pilot_done.txt
