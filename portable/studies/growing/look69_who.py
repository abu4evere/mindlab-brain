"""Look 69, asked after the result: who died when, and do the buried fruits matter? Reads the saved lives only."""
import json
import sys

import numpy as np

from survive import ARMS, file

L = lambda arm: [(s, json.loads(file(arm, s).read_text())) for s in range(6) if file(arm, s).exists()]
YEAR, SUMMER = 4_000, 2_000
print("learning arms: the first ones (12 in each land)")
for arm in ("hides", "rots", "no scent"):
    F = [x for _, r in L(arm) for x in r["lives"] if x["parent"] < 0]
    d = np.array([x["died"] if x["died"] else 10 ** 9 for x in F])
    print(f"  {arm:9s} of {len(F)}: starved in the first summer {np.mean(d <= 2000):.0%}, in the first winter {np.mean((d > 2000) & (d <= 4000)):.0%}, died later {np.mean((d > 4000) & (d < 10 ** 9)):.0%}; had a child {np.mean([x['children'] > 0 for x in F]):.0%}")
print("bodies after the first winter (step 4,000) and what became of the land")
for arm in ("hides", "rots", "no scent"):
    print(f"  {arm:9s}", "; ".join(f"{(r['parts'][1][0] if len(r['parts']) > 1 else 0)} -> {'lives on' if r['alive'] else 'dead at ' + str(r['end'])}" for _, r in L(arm)))
print("the lands that live on")
for arm in ("hides", "no scent"):
    for s, r in L(arm):
        if not r["alive"]:
            continue
        K = [x for x in r["lives"] if x["parent"] >= 0]
        w = [x for x in r["lives"] if x["why"] == "hunger" and x["died"] > 8_000]
        first, last = [[x for x in K if a <= x["born"] < b] for a, b in ((0, 24_000), (24_000, 40_000))]
        early = lambda q: f"{np.mean([x['why'] == 'hunger' and x['died'] - x['born'] < 1_000 for x in q]):.0%} of {len(q)}"
        P = np.array([p[1:9] for p in r["parts"]])
        ratio = lambda q: f"{sum(x['dug'] + x['stolen'] for x in q) / max(1, sum(x['stored'] for x in q)):.0%} of {sum(x['stored'] for x in q)} dug up again, {sum(x['stolen'] for x in q)} by another"
        print(f"  {arm} land {s}: generations {max(x['generation'] for x in r['lives'])}, children {len(K)}, starved in winter {np.mean([(x['died'] - 1) % YEAR >= SUMMER for x in w]):.0%} of {len(w)}; children who starve early: first half {early(first)}, later {early(last)}")
        print(f"      dug of 1,000 steps, years 1-3 {1000 * np.average(P[:6, 5], weights=P[:6, 7]):.1f}, years 10-12 {1000 * np.average(P[-6:, 5], weights=P[-6:, 7]):.1f}; {ratio(r['lives'])}; good bites summer {1000 * P[4::2, 0].mean():.0f}, winter {1000 * P[5::2, 0].mean():.0f}")
        up = {x["name"]: x["parent"] for x in r["lives"]}
        root = lambda k: k if up[k] < 0 else root(up[k])
        print(f"      everybody alive at the end comes from {len({root(x['name']) for x in r['lives'] if not x['died']})} of the 12 first ones")
R = [x for _, r in L("random") for x in r["lives"]]
print(f"random moves: {sum(x['dug'] + x['stolen'] for x in R) / sum(x['stored'] for x in R):.0%} of {sum(x['stored'] for x in R)} dug up again")
