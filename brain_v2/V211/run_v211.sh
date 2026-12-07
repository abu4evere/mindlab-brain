#!/bin/bash
# V2-11 on one cloud machine: bash run_v211.sh "SEEDS" PARALLEL.
# For each seed: FREE, CAPACITY-CTRL, SEP-HEAD (adapt 250k in Crafter, 3 frozen checkpoint evals, then battery + BP),
# FROZEN-SHARED (battery + BP on SEP-HEAD's 250k checkpoint), and BEST (eval 0k, battery + BP). Never edit while running.
cd ~/mindlab/brain_v2/V211; CPY=$HOME/exam_crafter/.venv/bin/python; MPY=$HOME/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output home
run_home() {
  who=$1; s=$2; o=$3
  $MPY v211_home.py battery $who $s >> $o 2>&1 || echo "FAILED battery $who $s"
  for t in L2 R2 R5d M2 M2e G2 A2 A5s; do $MPY v211_home.py bp $t $who $s >> $o 2>&1 || echo "FAILED bp $t $who $s"; done
}
job() {
  w=$1; s=$2; o=output/run_${w}_$s.out
  if [ "$w" = BEST ]; then
    $CPY v211.py eval BEST $s 0 > $o 2>&1 || echo "FAILED eval BEST $s"
    run_home BEST $s $o
  else
    $CPY v211.py adapt $w $s > $o 2>&1 || { echo "FAILED adapt $w $s"; return; }
    for ck in 50 150 250; do $CPY v211.py eval $w $s $ck >> $o 2>&1 || echo "FAILED eval $w $s $ck"; done
    run_home $w $s $o
    if [ "$w" = SEP-HEAD ]; then
      run_home FROZEN-SHARED $s $o
    fi
  fi
  echo "done $w $s $(date '+%F %T')"
}
export -f job run_home; export CPY MPY
{ for w in FREE CAPACITY-CTRL SEP-HEAD; do for s in $1; do echo "$w $s"; done; done
  for s in $1; do echo "BEST $s"; done; } | xargs -P $2 -L 1 bash -c 'job "$0" "$1"' >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
