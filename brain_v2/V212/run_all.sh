#!/bin/bash
# usage: run_all.sh JOBLIST N  -> output/jobs.log ("done ARM SEED" / "FAILED ..."), "all finished" at the end
cd "$(dirname "$0")"; mkdir -p output
xargs -P $2 -L 1 bash run_main.sh < $1 >> output/jobs.log 2>&1
echo "all finished $(date)" >> output/jobs.log
