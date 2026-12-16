#!/bin/bash
# SHAPE-1 on one cloud: (Google) wait for the step-6 jobs, build the engine, run the checks, then the childhoods.
#   nohup bash go_shape1.sh P JOBFILE WAIT_S6 > output/go_shape1.out 2>&1 < /dev/null &
cd "$(dirname "$0")"
P=$1; FILE=$2; WAIT=$3
mkdir -p output
if [ "$WAIT" = "1" ]; then
  until grep -q "all finished" ../../fast/S6/output/jobs_$(hostname).log 2>/dev/null; do sleep 120; done
fi
echo "start $(date '+%F %T')"
(cd ../../fast && $HOME/venv/bin/python build.py) || exit 1
(cd ../../fast && OMP_NUM_THREADS=1 $HOME/venv/bin/python check_graph.py > ../brain_v2/SHAPE/output/check_graph.out 2>&1)
if tail -1 ../../fast/check_graph_$(hostname).log | grep -q "All: PASS"; then
  echo "checks passed $(date '+%F %T')"
  bash run_shape1.sh "$P" "$FILE"
else
  echo "checks FAILED $(date '+%F %T')"
fi
