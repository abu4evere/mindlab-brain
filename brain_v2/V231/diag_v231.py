"""V2-31 descriptive diagnostics after the data (not in the verdict): lives with no poison at all, poison per life,
first poison bite, lives reaching a first sickness.  python diag_v231.py > diag_v231_out.txt"""
import json

import numpy as np


def lives(arm, d, s):
    p = f"output/test/{arm}-{d}_{s}.json" if arm != "NOWATCH" else f"output/retest/WARY-{d}_{s}.json"
    return json.load(open(p))["lives"]


for d in "SL":
    print("== delay", 14 if d == "S" else 42)
    for arm in ("WATCH", "NOWATCH", "SHAM", "HARM"):
        lv = [x for s in range(1, 17) for x in lives(arm, d, s)]
        fs = [x["first_sick"] for x in lv if x["first_sick"] >= 0]
        fp = [x["t1_p"] for x in lv if x["t1_p"] >= 0]
        print(f"{arm:8s} lives {len(lv)}; any own sickness {np.mean([x['first_sick'] >= 0 for x in lv]):.3f}; "
              f"first sickness median {np.median(fs):.0f}; first poison bite median {np.median(fp):.0f}; "
              f"no poison at all {np.mean([x['bites_p'] == 0 for x in lv]):.3f}; poison per life "
              f"{np.mean([x['bites_p'] for x in lv]):.2f}; P1 {np.mean([x['poison_before_sick'] for x in lv]):.3f}")
