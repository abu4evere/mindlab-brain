#!/bin/bash
# SHAPE-1 runner: P jobs at once from a job file (one per line: "home ARM SEED" or "job ARM SEED COST").
#   nohup bash run_shape1.sh 16 jobs_oracle.txt > runner.out 2>&1 &
# Each job's output goes to output/logs/<job>.out; a line per finished job in output/jobs_<host>.log.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=$1
FILE=$2
mkdir -p output/logs
HOST=$(hostname)
grep -v '^\s*$' "$FILE" | xargs -P "$P" -L 1 bash -c '
  name=$(echo "$*" | tr " " "_")
  if $HOME/venv/bin/python shape1.py "$@" > output/logs/$name.out 2>&1; then
    echo "done $* $(date "+%F %T")" >> output/jobs_'"$HOST"'.log
  else
    echo "FAILED $* $(date "+%F %T")" >> output/jobs_'"$HOST"'.log
  fi' _
echo "all finished $(date "+%F %T")" >> output/jobs_$HOST.log
