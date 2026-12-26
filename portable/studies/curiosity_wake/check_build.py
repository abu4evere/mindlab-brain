"""Checks of the build before any pilot run. python check_build.py saved|snake|record|shams"""
import json, sys
import numpy as np
import run_wake as W
what = sys.argv[1]
lives = lambda info: [(x["steps"], x["meals"]) for x in info["lives"]]
if what == "saved":      # "today" is the saved v1.1 Bob, choice by choice (seed 408, lives 1-2)
    info, rows = W.run("new", "today", 408, lives=2, save=False)
    d = json.load(open("D:/mindlab/portable/output/curiosity_v12_check/v11-real_408.json")); old = [r for r in d["rows"] if r[0] < 2]
    print("today = saved v1.1:", [(int(r[0]), r[1], r[2], r[3]) for r in rows] == [(r[0], r[1], r[2], r[3]) for r in old], len(rows), "steps; today's choice = his choice:", all(r[3] == r[4] for r in rows))
elif what == "snake":    # and the saved Snake Bob (seed 202, 12 lives)
    info, rows = W.run("snake", "today", 202, lives=12, save=False)
    old = json.load(open("D:/mindlab/portable/output/candidate_b_val/snake/candidate_seed_202.json"))["lives"][:12]
    print("snake today = saved:", [(x["steps"], x["apples"], x["death"]) for x in info["lives"]] == [(x["steps"], x["apples"], x["reason"]) for x in old])
elif what == "record":   # the recorder changes nothing
    for arm in ("stale", "surprise"):
        a, b = (W.run("same", arm, 408, t=100, q=3.0, lives=3, save=False, record=r)[0] for r in (True, False))
        print(arm, "with and without the recorder:", lives(a) == lives(b), lives(a), "alarms", a["alarms"], b["alarms"])
else:                    # the shams do what they say
    import dataclasses
    from portable.config import before_here as Config
    cfg = dataclasses.replace(Config(), lp_wake="stale", lp_stale_t=100); p = W.StaleSham(cfg, 4, np.random.default_rng(0)); p.deal = np.random.default_rng(1)
    z = np.zeros(cfg.d_z); r = p.region(z)
    for a, n in ((0, 30), (1, 20), (2, 10)):
        for _ in range(n): p.observe(r, a, 0.1, 0.1)
    p.max_felt = 8.0; true = [W.LearningProgress.age(p, r, a) for a in range(4)]; seen = []
    for _ in range(600): p._protos[r] = z.copy(); p._dealt = None; W.StaleSham.region(p, z); q = p._dealt[0]; seen.append(tuple(p.age(r, a) for a in range(4)) if q == r else None)
    seen = [s for s in seen if s]
    print("true ages", true, "| dealt: same three ages every time:", all(sorted(s[:3]) == sorted(true[:3]) and s[3] is None for s in seen), "| each button's mean age", np.round(np.mean([s[:3] for s in seen], 0), 1), "of", np.mean(true[:3]), "over", len(seen))
    s = W.SurpriseSham(dataclasses.replace(Config(), lp_wake="surprise"), 4, np.random.default_rng(0)); s.deal = np.random.default_rng(1); s.rate = 0.002
    for _ in range(50000): s.observe(0, 0, 0.1, 0.1)
    print("random bell at rate 0.002 over 50,000 steps:", s.n_alarms, "alarms (expected 100)")
