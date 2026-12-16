#!/bin/bash
# Step 6 on one cloud: wait until this machine's share of V2-28b has finished, build the engine, a short check, then
# the jobs.   nohup bash go_s6.sh NJOBS_V228B P JOBFILE > output/go_s6.out 2>&1 < /dev/null &
cd "$(dirname "$0")"
N=$1; P=$2; FILE=$3
L=../../brain_v2/V228b/output/jobs_$(hostname).log
until [ "$(grep -c '^\(done\|FAILED\) job' $L 2>/dev/null)" -ge "$N" ] && ! pgrep -f "v228b.py job" > /dev/null; do
  sleep 120
done
echo "V2-28b finished here $(date '+%F %T')"
(cd .. && $HOME/venv/bin/python build.py) || exit 1
(cd .. && OMP_NUM_THREADS=1 $HOME/venv/bin/python check_adult.py 2000 > S6/output/check_adult.out 2>&1)
if tail -1 ../check_adult_$(hostname).log | grep -q "All: PASS"; then
  echo "check passed $(date '+%F %T')"
  bash run_s6.sh "$P" "$FILE"
else
  echo "check FAILED $(date '+%F %T')"
fi
