#!/bin/bash
# V2-10 on one cloud machine: bash run_v210.sh "SEEDS" PARALLEL. For each seed: the 4 arms (learn 250k in Crafter, the
# 3 frozen checkpoint evals, KL on the bank, then V2-7's battery and the Bob Profile of the 250k brain), and BEST's own
# eval, battery and Bob Profile. Never edit while jobs run.
cd ~/mindlab/brain_v2/V210; CPY=$HOME/exam_crafter/.venv/bin/python; MPY=$HOME/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output home
job() {
  w=$1; s=$2; o=output/run_${w}_$s.out
  if [ "$w" = BEST ]; then
    $CPY v210.py eval BEST $s 0 > $o 2>&1 || echo "FAILED eval BEST $s"
  else
    $CPY v210.py adapt $w $s > $o 2>&1 || { echo "FAILED adapt $w $s"; return; }
    for ck in 50 150 250; do $CPY v210.py eval $w $s $ck >> $o 2>&1 || echo "FAILED eval $w $s $ck"; done
    $CPY v210.py kl $w $s >> $o 2>&1 || echo "FAILED kl $w $s"
  fi
  $MPY v210_home.py battery $w $s >> $o 2>&1 || echo "FAILED battery $w $s"
  for t in L2 R2 R5d M2 M2e G2 A2 A5s; do $MPY v210_home.py bp $t $w $s >> $o 2>&1 || echo "FAILED bp $t $w $s"; done
  echo "done $w $s $(date '+%F %T')"
}
export -f job; export CPY MPY
{ for w in FREE REPLAY-IS CRAFTER-REPLAY CRITIC-REPLAY; do for s in $1; do echo "$w $s"; done; done
  for s in $1; do echo "BEST $s"; done; } | xargs -P $2 -L 1 bash -c 'job "$0" "$1"' >> output/jobs_$(hostname).log 2>&1
echo "all finished $(date '+%F %T')" >> output/jobs_$(hostname).log
