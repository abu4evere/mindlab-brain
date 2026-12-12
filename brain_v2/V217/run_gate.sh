#!/bin/bash
# V2-17 gate: the memory alone (seeds 1-4, W and U), then G1/G3 evaluation and the G2 behaviour probe, then the rule.
cd "$(dirname "$0")"; PY=${PY:-python}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output/gate
for s in 1 2 3 4; do for w in W U; do echo "gate-train $s $w"; done; done | xargs -P 8 -L 1 sh -c "$PY v217.py \$0 \$1 \$2 >> output/gate/run.log 2>&1 || echo FAILED \$0 \$1 \$2 >> output/gate/run.log"
for s in 1 2 3 4; do echo "gate-eval $s"; echo "gate-behave $s"; done | xargs -P 8 -L 1 sh -c "$PY v217.py \$0 \$1 >> output/gate/run.log 2>&1 || echo FAILED \$0 \$1 >> output/gate/run.log"
$PY analyse_v217.py gate > output/gate/gate.out 2>&1
echo "gate finished $(date)" >> output/gate/run.log
