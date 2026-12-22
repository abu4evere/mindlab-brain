"""Curiosity v1.2 step A: read the record-only rerun (log_regions.py) and answer three questions.

Q1 (A5): do the enabling switch's lamp-on and lamp-off presses fall in separate situations (regions) or the same ones?
Q2 (A4): per situation-and-switch key, was the action error still falling when progress kept paying, and does
         progress fade once the error has levelled off?
Q3 (A4): how much progress is paid early in lives 1-4 (after the reshuffle) compared with life 0?
Also: how many regions are used, and how unevenly.

  python portable/studies/curiosity_v12/diagnose_regions.py
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

IN = Path(r"D:\mindlab\portable\output\curiosity_v12_regions")
SEEDS = range(100, 116)


def load(s):
    d = json.loads((IN / f"regions_{s}.json").read_text(encoding="utf-8"))
    c = {k: i for i, k in enumerate(d["cols"])}
    return d, c


def main():
    print("# Curiosity v1.2 step A: what the record-only rerun shows\n")
    print(f"matches frozen Part A: {sum(load(s)[0]['matches_frozen'] for s in SEEDS)}/16 seeds\n")
    # regions used
    shares, overlap_w, err_split, lp_split = [], [], defaultdict(list), defaultdict(list)
    q2 = {"falling": [], "level": []}
    early = defaultdict(list)
    for s in SEEDS:
        d, c = load(s)
        R = d["rows"]
        cnt = Counter(r[c["region"]] for r in R)
        shares.append(sorted((v / len(R) for v in cnt.values()), reverse=True))
        # Q1: enabling-switch presses by lamp state, per life (roles reshuffle between lives)
        for life in range(5):
            en = [r for r in R if r[c["life"]] == life and r[c["enabling"]] == 1 and r[c["t"]] >= 1000]
            on = Counter(r[c["region"]] for r in en if r[c["lamp_on"]] == 1)
            off = Counter(r[c["region"]] for r in en if r[c["lamp_on"]] == 0)
            if sum(on.values()) >= 10 and sum(off.values()) >= 10:
                shared = sum(v for k, v in on.items() if k in off) / sum(on.values())
                overlap_w.append(shared)
            for r in en:
                err_split[r[c["lamp_on"]]].append(r[c["e_action"]])
                lp_split[r[c["lamp_on"]]].append(r[c["lp_sig"]])
        # Q2: per (life, region, switch button) key, blocks of 40 visits
        keys = defaultdict(list)
        for r in R:
            if r[c["role"]] == "switch":
                keys[(r[c["life"]], r[c["region"]], r[c["a"]])].append((r[c["e_action"]], r[c["lp_sig"]]))
        for k, v in keys.items():
            if len(v) < 200:
                continue
            e = np.array([x[0] for x in v]); g = np.array([x[1] for x in v])
            for i in range(120, len(v) - 40 + 1, 40):           # compare each 40-visit block with the one before
                prev, cur = e[i - 40:i].mean(), e[i:i + 40].mean()
                level = (prev - cur) < 0.1 * prev                 # less than a 10% further fall
                q2["level" if level else "falling"].append(g[i:i + 40].mean())
        # Q3: progress in the first 300 steps of each life
        for life in range(5):
            L = [r[c["lp_sig"]] for r in R if r[c["life"]] == life and r[c["t"]] <= 300]
            if L:
                early[life].append(float(np.mean(L)))
    m = np.mean([x + [0] * (8 - len(x)) for x in shares], 0)
    print("## Regions used (share of steps in each of the 8 regions, largest first, mean over seeds)")
    print("- " + ", ".join(f"{x:.3f}" for x in m) + "\n")
    print("## Q1 (A5): enabling switch, lamp on vs lamp off (steps >= 1000)")
    print(f"- share of lamp-on presses that fall in a region also used for lamp-off presses: mean {np.mean(overlap_w):.3f} "
          f"over {len(overlap_w)} lives (1.0 = never told apart)")
    for k in (0, 1):
        print(f"- lamp {'on' if k else 'off'}: presses {len(err_split[k])}, action error {np.mean(err_split[k]):.4f}, "
              f"progress paid per press {np.mean(lp_split[k]):.4f}")
    print("\n## Q2 (A4): progress on a situation-and-switch key, by whether its error is still falling")
    for k in ("falling", "level"):
        print(f"- {k} (40-visit blocks): {len(q2[k])} blocks, mean progress paid {np.mean(q2[k]):.4f}")
    print("\n## Q3 (A4): progress paid per step in the first 300 steps of each life (mean over seeds)")
    for life in range(5):
        print(f"- life {life}: {np.mean(early[life]):.4f}")


if __name__ == "__main__":
    main()
