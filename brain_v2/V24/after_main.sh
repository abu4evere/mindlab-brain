#!/bin/bash
# V2-4: the second computer's share (jobs_pc.txt), split by where the walkers live (Google holds RM_CS 12-16, Oracle 1-11),
# started when this machine's own share has finished.  usage: after_main.sh JOBFILE SLOTS
cd "$(dirname "$0")"
until grep -q "all finished" output/main_jobs.log 2>/dev/null; do sleep 120; done
export PY=$HOME/venv/bin/python
xargs -P "$2" -L 1 ./run_arm.sh < "$1" >> output/extra_jobs.log 2>&1
echo "all finished" >> output/extra_jobs.log
