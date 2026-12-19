#!/bin/bash
# V2-34 on the Azure VM: build both engines (V2-34's and V2-33's for check 1), run the 9 checks, then the jobs if 9/9.
#   nohup bash go.sh 4 jobs_azure.txt > go.out 2>&1 &
cd ~/mindlab/fast && ~/venv/bin/python build.py
cd ~/mindlab/brain_v2/V234/output/checks/prev/fast && ~/venv/bin/python build.py
cd ~/mindlab/brain_v2/V234
~/venv/bin/python check_v234.py 30000 > checks.out 2>&1
if grep -q "9/9 checks pass" checks.out; then bash run_v234.sh "$1" "$2" > runner.out 2>&1; else echo CHECKS FAILED >> checks.out; fi
