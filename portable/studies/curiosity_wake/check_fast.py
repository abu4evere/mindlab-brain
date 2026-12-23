"""Is the C++ engine the same Bob? Reruns finished Python runs with it and compares every step of every life (choices, situations,
today's choice, his own first choice, needs) and the outcomes. python check_fast.py pilot T300 800 801 ... | saved 400 ... | snake 200 ..."""
import json
import sys

import numpy as np

import run_wake as W

what, args = sys.argv[1], sys.argv[2:]
P = "D:/mindlab/portable/output/"
for x in (args[1:] if what == "pilot" else args):
    s = int(x)
    if what == "pilot":
        arm = "stale" if args[0][0] == "T" else "surprise"
        f = np.load(f"{P}curiosity_wake_pilot/{args[0]}/same_{arm}_{s}.npz")
        old, was = f["rows"], json.loads(str(f["info"]))
        info, rows = W.run("same", arm, s, t=was["t"], q=was["q"], save=False)
        new = np.array(rows, np.float32)
        ok = old.shape == new.shape and np.array_equal(old, new) and [(l["steps"], l["meals"]) for l in was["lives"]] == [(l["steps"], l["meals"]) for l in info["lives"]] and was["alarms"] == info["alarms"]
        diff = None if ok else next((i for i in range(min(len(old), len(new))) if not np.array_equal(old[i], new[i])), min(len(old), len(new)))
    elif what == "saved":
        d = json.load(open(f"{P}curiosity_v12_check/v11-real_{s}.json"))
        info, rows = W.run("new", "today", s, save=False)
        a, b = [tuple(r[:4]) for r in d["rows"]], [(r[0], r[1], r[2], r[3]) for r in rows]
        ok, new = a == b, rows
        diff = None if ok else next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
    else:
        old = json.load(open(f"{P}candidate_b_val/snake/candidate_seed_{s}.json"))["lives"][:40]
        info, new = W.run("snake", "today", s, save=False)
        a, b = [(l["steps"], l["apples"], l["reason"]) for l in old], [(l["steps"], l["apples"], l["death"]) for l in info["lives"]]
        ok, diff = a == b, next((i for i in range(len(a)) if a[i] != b[i]), None)
    print(what, args[0] if what == "pilot" else "", s, "SAME" if ok else f"DIFFERENT from {'life' if what == 'snake' else 'step'} {diff}", len(new), "steps", info["seconds"], "s", flush=True)
