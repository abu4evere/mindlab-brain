#!/bin/bash
# V2-22 on a cloud machine: bash run_cloud.sh "SEEDS" PARALLEL. One job = one arm and seed: train 750k, then the frozen
# tests at A500, B50, B150, B250. Never edit while jobs run.
cd ~/mindlab/brain_v2/V222; PY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
job() {
  o=output/job_$1_$2.out
  $PY v222.py train $1 $2 > $o 2>&1 || { echo "FAILED train $1 $2"; return; }
  for ck in A500 B50 B150 B250; do $PY v222.py test $1 $2 $ck >> $o 2>&1 || echo "FAILED test $1 $2 $ck"; done
  echo "done $1 $2 $(date '+%F %T')"
}
export -f job; export PY
{ for s in $1; do for a in EDGE RANDOM-FOOD HOME; do echo "$a $s"; done; done; } | \
  xargs -P $2 -L 1 bash -c 'job "$0" "$1"' >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
