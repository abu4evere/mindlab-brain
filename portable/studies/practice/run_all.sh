# the whole look: the dose on 4000-4023, then the chosen one read on 4024-4047, then the same on 4000-4023 for all 48
set -e
export PYTHONIOENCODING=utf-8
cd "$(dirname "$0")"
date
python practice_look.py dose > dose_out.txt 2> look_err.txt
K=$(cat ../../output/practice/chosen.txt)
date; echo "chosen $K"
python practice_look.py read $K 4024 > read_out.txt 2>> look_err.txt
date
python practice_look.py read $K 4000 > read_out_first.txt 2>> look_err.txt
python practice_look.py show $K > all_out.txt
date; echo "ALL DONE"
