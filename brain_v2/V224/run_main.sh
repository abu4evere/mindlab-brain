#!/bin/bash
# V2-24's main runs on a Linux machine: bash run_main.sh "SEEDS" "GAMMAS" "PPO_SEEDS" PARALLEL
# Each GRU job = one seed and discount (home, then that discount's season arms and all tests); each PPO job = one seed.
cd ~/mindlab/brain_v2/V224; PY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
{ for g in $2; do for s in $1; do echo "job $s $g"; done; done; for s in $3; do echo "ppo $s x"; done; } | \
  xargs -P $4 -L 1 bash -c '$0 v224.py $1 $2 $([ "$1" = job ] && echo $3) > output/$1_$2_$3.out 2>&1 && echo "done $1 $2 $3 $(date "+%F %T")" || echo "FAILED $1 $2 $3 $(date "+%F %T")"' $PY >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
