#!/bin/bash
# V2-15 feasibility pilot: oracles and FROZEN seeds 1-4 on the pilot lands for every L. Never edit while jobs run.
cd "$(dirname "$0")"; PY=${PY:-python}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output/pilot
for L in 150 165 180 195 210; do for w in O-FED O-FILL FROZEN-1 FROZEN-2 FROZEN-3 FROZEN-4; do echo "$w $L"; done; done |
  xargs -P ${P:-16} -L 1 sh -c "$PY v215.py pilot \$0 \$1 > output/pilot/run_\$0_\$1.out 2>&1 && echo done \$0 \$1 || echo FAILED \$0 \$1" >> output/pilot/jobs.log
echo "pilot finished $(date)" >> output/pilot/jobs.log
