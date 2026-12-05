#!/bin/bash
# CX3 on Google: the Mind Lab side for the frozen brains: BEST's battery (1-8) and the Bob Profile of BEST (1-16), MBB
# (1-8) and NOBUMP (1-8). Never edit while jobs run.
cd ~/mindlab/exam_crafter; MPY=$HOME/venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p CX3/output
{ for s in 1 2 3 4 5 6 7 8; do echo "battery BEST $s"; done
  for t in L2 R2 R5d M2 M2e G2 A2 A5s; do for s in $(seq 1 16); do echo "bp $t BEST $s"; done
    for w in MBB NOBUMP; do for s in 1 2 3 4 5 6 7 8; do echo "bp $t $w $s"; done; done; done; } | \
  xargs -P 8 -L 1 bash -c '$0 cx3_home.py "$@" >> CX3/output/home_google.out 2>&1 && echo "done $*" || echo "FAILED $*"' $MPY >> CX3/output/google_jobs.log 2>&1
echo "all finished" >> CX3/output/google_jobs.log
