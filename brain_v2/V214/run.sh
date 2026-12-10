#!/bin/bash
cd "$(dirname "$0")"; mkdir -p output
seq 1 16 | xargs -P 16 -I{} sh -c "OMP_NUM_THREADS=1 $HOME/venv/bin/python v214.py job {} > output/job_{}.out 2>&1 && echo done {} || echo FAILED {}" >> output/jobs.log
echo "all finished $(date)" >> output/jobs.log
