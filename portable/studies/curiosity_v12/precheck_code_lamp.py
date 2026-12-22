"""Curiosity v1.2 pre-check (round 1, ChatGPT's doubt): does Bob's slow code (what situations are formed from) keep the
difference between pressing the food-enabling switch with its lamp on and with it off?

For each life of the record-only rerun with codes (log_regions.py --zslow), the enabling-switch presses after step 1000:
a linear probe (least squares on the code, threshold 0.5) trained on the first half of the presses in time and tested
on the second half; accuracy against always guessing the more common state. Also the distance between the two states'
mean codes against the spread inside each state.

  python portable/studies/curiosity_v12/precheck_code_lamp.py 100 101 102 103
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

IN = Path(r"D:\mindlab\portable\output\curiosity_v12_regions")


def main(seeds):
    acc, base, ratio = [], [], []
    for s in seeds:
        d = json.loads((IN / f"regions_z_{s}.json").read_text(encoding="utf-8"))
        c = {k: i for i, k in enumerate(d["cols"])}
        for life in range(5):
            R = [r for r in d["rows"] if r[c["life"]] == life and r[c["enabling"]] == 1 and r[c["t"]] >= 1000]
            if len(R) < 60:
                continue
            X = np.array([r[c["z_slow"]] for r in R]); y = np.array([r[c["lamp_on"]] for r in R], float)
            if y.min() == y.max():
                continue
            h = len(R) // 2
            A = np.c_[X[:h], np.ones(h)]
            w, *_ = np.linalg.lstsq(A, y[:h], rcond=None)
            pred = (np.c_[X[h:], np.ones(len(R) - h)] @ w) > 0.5
            acc.append(float(np.mean(pred == (y[h:] > 0.5))))
            base.append(float(max(y[h:].mean(), 1 - y[h:].mean())))
            m1, m0 = X[y > 0.5].mean(0), X[y < 0.5].mean(0)
            within = np.sqrt((X[y > 0.5].var(0).sum() + X[y < 0.5].var(0).sum()) / 2)
            ratio.append(float(np.linalg.norm(m1 - m0) / within))
    print(f"lives tested: {len(acc)}")
    print(f"held-out probe accuracy: mean {np.mean(acc):.3f} (min {np.min(acc):.3f}); always-the-common-state: {np.mean(base):.3f}")
    print(f"distance between the two states' mean codes / spread within a state: mean {np.mean(ratio):.2f}")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]])
