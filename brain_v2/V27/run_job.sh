#!/bin/bash
# V2-7: one job = one family, agent and seed (v27.py run). usage: run_job.sh FAMILY AGENT SEED. Never edit while jobs run.
cd "$(dirname "$0")"; PY=${PY:-python}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
$PY v27.py run "$1" "$2" "$3" >> "output/log_$1_$2_$3.out" 2>&1 && echo "done $1 $2 $3" || echo "FAILED $1 $2 $3"
