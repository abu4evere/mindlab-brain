#!/bin/bash
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for c in script greedy random; do python heldout_w3p.py run $c; done
for a in MB MBb HR; do for s in 1 2 3 4 5 6 7 8; do python heldout_w3p.py run $a $s; done; done
python heldout_w3p.py analyse > analyse.out 2>&1
echo "all done $(date)" >> run_all.log
