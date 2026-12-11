#!/bin/bash
# V2-15 main runs: one job = ARM SEED (needs L.json from the pilot). Trained arms: train 1M steps, then tests in their own
# world (W arms also AO, WO and the 250k/500k/750k snapshots on W), then the home battery. FROZEN: W, AO, WO, battery.
# RULE: W only. Never edit this file while jobs run.  usage: run_main.sh ARM SEED
cd "$(dirname "$0")"; PY=${PY:-python}; arm=$1; s=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p output
log=output/job_${arm}_${s}.out
case $arm in
  FROZEN) for w in W AO WO; do $PY v215.py test FROZEN $s $w >> $log 2>&1 || echo "FAILED test $w $arm $s"; done
          $PY v215.py battery FROZEN $s >> $log 2>&1 || echo "FAILED battery $arm $s" ;;
  RULE)   $PY v215.py test RULE $s W >> $log 2>&1 || echo "FAILED test W $arm $s" ;;
  *)      [ -f output/net_${arm}_${s}.npz ] || $PY v215.py train $arm $s > output/train_${arm}_${s}.out 2>&1 || { echo "FAILED train $arm $s"; exit 1; }
          if [[ $arm == *-U ]]; then
            $PY v215.py test $arm $s U >> $log 2>&1 || echo "FAILED test U $arm $s"
          else
            for w in W AO WO; do $PY v215.py test $arm $s $w >> $log 2>&1 || echo "FAILED test $w $arm $s"; done
            for t in _snap250k _snap500k _snap750k; do $PY v215.py test $arm $s W $t >> $log 2>&1 || echo "FAILED test W $arm $s $t"; done
          fi
          $PY v215.py battery $arm $s >> $log 2>&1 || echo "FAILED battery $arm $s" ;;
esac
echo "done $arm $s"
