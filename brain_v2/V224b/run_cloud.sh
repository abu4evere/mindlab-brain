#!/bin/bash
# V2-24b seeds on a cloud machine (amendment A1c): bash run_cloud.sh THREADS "SEEDS"
# Each job resumes from its own safety copies if they exist (output/*_part*), so the same seed can move machines.
cd "$(dirname "$0")"
T=$1
export OMP_NUM_THREADS=$T OPENBLAS_NUM_THREADS=$T MKL_NUM_THREADS=$T V224B_THREADS=$T
mkdir -p output/logs
HOST=$(hostname)
for s in $2; do
  ( if $HOME/venv/bin/python v224b.py job $s 0.99 >> output/logs/job_${s}_0.99.out 2>&1; then
      echo "done job $s 0.99 $(date "+%F %T")" >> output/jobs_$HOST.log
    else
      echo "FAILED job $s 0.99 $(date "+%F %T")" >> output/jobs_$HOST.log
    fi ) &
done
wait
echo "all finished $(date "+%F %T")" >> output/jobs_$HOST.log
