#!/bin/bash
# Night of 25 to 26 Dec 2026: waits for look 31, then looks 33, 34 (KEEP), 32 (HERE), 34 (BOTH) and the newborns, one after the other, 6 workers.
cd "$(dirname "$0")" || exit 1
export PYTHONIOENCODING=utf-8
O=../../output
mkdir -p $O/keep
until grep -q ALLDONE $O/half/trips.log; do sleep 20; done
python keep.py houses 6 > $O/keep/houses.log 2>&1
python keep.py trips 6 keep > $O/keep/trips_keep.log 2>&1
python keep.py trial 6 > $O/keep/trial.log 2>&1
(cd ../half && python here.py run 6 > $O/half/here.log 2>&1)
python keep.py trips 6 both > $O/keep/trips_both.log 2>&1
date
for f in keep/houses keep/trips_keep keep/trial half/here keep/trips_both; do echo "$f: $(tail -n 1 $O/$f.log)"; done
