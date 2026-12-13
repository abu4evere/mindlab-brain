#!/bin/bash
# V2-20 runs: one job = ARM SEED, tests only (saved brains): LONG, THREE, SPARSE, SHORT, SHORT-AO, SHORT-WO, 50 lives
# each. Resumes a half-written file. Never edit while jobs run.
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
$PY v220.py job $arm $s >> output/job_${arm}_${s}.out 2>&1 || { echo "FAILED $arm $s"; exit 1; }
echo "done $arm $s"
