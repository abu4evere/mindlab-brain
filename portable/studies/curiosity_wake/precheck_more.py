"""More read-only counts for the draft (saved v11-real runs, lives 2-5, the first 210 steps: the time he has before he starves
if he never eats). (a) Is there time to be paid for relearning (40 visits of one button in one situation)? (b) What do the lost
lives without an alarm look like?"""
import numpy as np
from precheck import load, surprise
Q, W40, W20, rows = 3, [], [], []
for s in range(400, 432):
    d, x = load("v11-real", s); z = np.nan_to_num(surprise(x))
    for l in range(1, 5):
        on = (x["life"] == l) & (x["t"] <= 210); keys = list(zip(x["situation"][on], x["a"][on]))
        n = np.array([keys.count(k) for k in set(keys)]); W40.append((n >= 40).sum()); W20.append(n.max() / len(keys))
        if not d["lives"][l]["survived"]:
            al = x["t"][(x["life"] == l) & (z > Q)]; T = d["lives"][l]["steps"]; a = x["a"][x["life"] == l][-100:]
            rows.append((s, l + 1, T, int(al[0]) if len(al) else None, int(((al > T - 210) & (al < T - 60)).sum()), len(set(a)), round(np.bincount(a).max() / len(a), 2)))
print(f"pairs with 40 visits or more in the first 210 steps: mean {np.mean(W40):.2f} per life, none in {np.mean(np.array(W40)==0):.0%} of lives; his most used pair takes {np.mean(W20):.0%} of the steps")
print("lost lives (seed, life, steps, first alarm, alarms 210-60 steps before death, buttons used in the last 100 presses, share of the most used):")
for r in rows: print("  ", r)
print("no alarm at all:", sum(r[3] is None for r in rows), "| no alarm in the 210-60 steps before death:", sum(r[4] == 0 for r in rows), "of", len(rows))
