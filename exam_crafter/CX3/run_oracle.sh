#!/bin/bash
# CX3 on Oracle: the 4 frozen arms (1M Crafter steps each) and the 8 ADAPT pipelines (learn 250k, 4 frozen checkpoint
# evaluations, then the Mind Lab battery and Bob Profile of the 250k brain). Never edit while jobs run.
cd ~/mindlab/exam_crafter; CPY=$HOME/exam_crafter/.venv/bin/python; MPY=$HOME/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p CX3/output
job() {
  case $1 in
    frozen) $CPY cx3.py frozen $2 1000000 > CX3/output/run_$2.out 2>&1 && echo "done frozen $2" || echo "FAILED frozen $2" ;;
    adapt) s=$2
      $CPY cx3.py adapt $s > CX3/output/run_adapt_$s.out 2>&1 || { echo "FAILED adapt $s"; return; }
      for ck in 0 50 150 250; do $CPY cx3.py eval $s $ck >> CX3/output/run_adapt_$s.out 2>&1 || echo "FAILED eval $s $ck"; done
      $MPY cx3_home.py battery ADAPT $s >> CX3/output/run_adapt_$s.out 2>&1 || echo "FAILED battery ADAPT $s"
      for t in L2 R2 R5d M2 M2e G2 A2 A5s; do $MPY cx3_home.py bp $t ADAPT $s >> CX3/output/run_adapt_$s.out 2>&1 || echo "FAILED bp $t ADAPT $s"; done
      echo "done adapt $s" ;;
  esac
}
export -f job; export CPY MPY
printf 'frozen MBB\nfrozen NOBUMP\nfrozen BEST\nfrozen RANDOM-5P\nadapt 1\nadapt 2\nadapt 3\nadapt 4\nadapt 5\nadapt 6\nadapt 7\nadapt 8\n' | \
  xargs -P 12 -L 1 bash -c 'job "$0" "$1"' >> CX3/output/oracle_jobs.log 2>&1
echo "all finished" >> CX3/output/oracle_jobs.log
