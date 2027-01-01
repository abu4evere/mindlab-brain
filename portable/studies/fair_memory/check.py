"""Checks before the first counted Bob. python check.py a|b|c|d (side by side)"""
import sys
import fair as F
import numpy as np
from portable.config import Config
from portable.fast.engine import FastAgent

k = sys.argv[1]
if k == "a":      # "today" is today's Bob and nothing else, step by step
    w, x = F.make_world("hidden_two"), F.make_world("hidden_two")
    him, me = F.make_bob("today", w, 71_900_001), FastAgent(Config(), np.random.default_rng([71_900_001, 1]))
    me.attach(x)
    o, p, same, n = w.reset(5), x.reset(5), True, 0
    for t in range(2500):
        a, b = him.act(o), me.act(p)
        same &= a == b
        o2, p2 = w.step(a), x.step(b)
        him.learn(o, a, o2); me.learn(p, b, p2)
        if o2.done:
            n += 1; o2, p2 = w.reset(5 + n), x.reset(5 + n)
        o, p = o2, p2
    print("a today = today's Bob alone, 2,500 steps:", same)
if k == "b":      # the life written down gives the same numbers as v27's own run
    r, v = F.live("hidden_two", "bank", 71_900_002), F.v27.run_eval_b("hidden_two", "full_v27_gated", 71_900_002)
    g = [2 * b[2] - 1 for b in r["bites"] if b[1] >= 1]
    d = [x for x in r["deaths"] if x[1] >= 1]
    print("b bank = v27's own run:", round(100 * float(np.mean(g)), 2) == v["whole"], round(100 * (1 - sum(x[3] for x in d) / len(d)), 2) == v["survival_pct"], v["n_bites"] == len(g), "| brains", r["brains"], v["final_k"], "| sec", r["sec"])
if k == "c":      # no_keep really never keeps; today_more really learns more
    r, m = F.live("hidden_two", "no_keep", 71_900_003, .5), F.live("hidden_two", "today_more", 71_900_003, .5)
    print("c no_keep brains:", r["brains"], "times it wanted to keep:", r["kept_at"], "sec", r["sec"], "| today_more sec", m["sec"], "bites", len(m["bites"]))
if k == "d":      # turned hands: the same world, left is right
    w, x = F.TurnedHands(), F.SnakeWorld()
    w.swapped = True; o, p = w.reset(3), x.reset(3); rng, ok = np.random.default_rng(1), True
    for t in range(3000):
        a = int(rng.integers(3)); o, p = w.step(a), x.step(2 - a)
        ok &= np.array_equal(o.senses, p.senses) and o.done == p.done
        if o.done:
            o, p = w.reset(10 + t), x.reset(10 + t)
    print("d turned hands = Snake with left and right swapped:", ok)
