#!/bin/bash
# V2-33 on one machine: build both engines, run the checks, then the jobs (P at once) if 6/6 pass.
#   nohup bash go.sh 4 jobs_azure.txt > go.out 2>&1 &
cd ~/mindlab/fast
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC -o libbobcore.so.new *.cpp && mv libbobcore.so.new libbobcore.so
cd ~/mindlab/brain_v2/V233/output/prev_build/fast && g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC -o libbobcore.so *.cpp
cd ~/mindlab/brain_v2/V233
~/venv/bin/python check_v233.py 30000 > checks.out 2>&1
if grep -q "6/6 checks pass" checks.out; then nohup bash run_v233.sh "$1" "$2" > runner.out 2>&1; else echo CHECKS FAILED >> checks.out; fi
