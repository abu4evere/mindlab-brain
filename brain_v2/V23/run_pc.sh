#!/bin/bash
cd /c/mindlab/brain_v2/V23
xargs -P 11 -L 1 ./run_arm.sh < jobs_pc.txt >> output/main_jobs_pc.log 2>&1
echo all finished >> output/main_jobs_pc.log
