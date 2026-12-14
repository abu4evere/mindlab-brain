#!/bin/bash
# V2-23 on a cloud machine: bash run_cloud.sh "SEEDS" PARALLEL. One job = one arm and seed: train 1M (skipped if the
# brain exists), then every frozen test and the arm's clamps (python v223.py job ARM SEED; tests resume by land).
cd ~/mindlab/brain_v2/V223; PY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
job() {
  $PY v223.py job $1 $2 > output/job_$1_$2.out 2>&1 && echo "done $1 $2 $(date '+%F %T')" || echo "FAILED $1 $2 $(date '+%F %T')"
}
export -f job; export PY
{ for a in MULTI SLOW ONE; do for s in $1; do echo "$a $s"; done; done; } | \
  xargs -P $2 -L 1 bash -c 'job "$0" "$1"' >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
