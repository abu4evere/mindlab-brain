# the whole look: all doses on 4000-4023, the choice, the chosen ones and their controls on 4024-4047, then on 4000-4023 for all 48
set -e
export PYTHONIOENCODING=utf-8
cd "$(dirname "$0")"
date; python context_look.py dose a 2> look_err.txt; date
python context_look.py dose b 2>> look_err.txt; date
python context_look.py choose > dose_out.txt; tail -1 dose_out.txt
python context_look.py read 4024 2>> look_err.txt; date
python context_look.py read 4000 2>> look_err.txt
python context_look.py show > all_out.txt
date; echo "ALL DONE"
