#!/bin/bash
# V2-21 on a cloud machine: bash run_cloud.sh "SEEDS" PARALLEL (resumable). Never edit while jobs run.
cd ~/mindlab/brain_v2/V221; PY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
job() { $PY v221.py run $1 $2 $3 > output/job_$3_$1_$2.out 2>&1 && echo "done $3 $1 $2 $(date '+%F %T')" || echo "FAILED $3 $1 $2"; }
export -f job; export PY
{ for s in $1; do for b in FROZEN FREE ANTIC2 ANTIC2R; do for w in W HOME; do echo "$b $s $w"; done; done; done; } | \
  xargs -P $2 -L 1 bash -c 'job "$0" "$1" "$2"' >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
