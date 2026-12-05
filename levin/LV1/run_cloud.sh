#!/bin/bash
# LV1 on a cloud VM after V2-9: waits for V2-9's "all finished" there, then runs its LV1 jobs.  usage: run_cloud.sh JOBS SLOTS
cd "$(dirname "$0")"; mkdir -p output
until grep -q "all finished" ../../brain_v2/V29/output/main_jobs.log 2>/dev/null; do sleep 120; done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
xargs -P "$2" -L 1 sh -c '$HOME/venv/bin/python lv1.py run "$0" "$1" > output/run_$0_$1.out 2>&1 && echo "done $0 $1" || echo "FAILED $0 $1"' < "$1" >> output/cloud_jobs.log 2>&1
echo "all finished" >> output/cloud_jobs.log
