"""V2-20 checks (before any data). python checks_v220.py > checks_v220.log
C1 with world W's settings, v220's life() reproduces saved V2-15 (FROZEN, RULE, FREE) and V2-17 (ANTIC2, ANTIC2R) test
   rows exactly (first 3 W lands, seed 1); C2 the conditions change only what they should (L, AUT, schedule, R) and
   reset afterwards; C3 THREE's schedules keep the frozen bounds on all 50 lands; C4 SHORT's autumns are 100 steps and
   its probes drop winters / autumns; C5 SPARSE's R = round(1.5 R); C6 a smoke life per condition and arm.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import v220  # noqa: E402
from v220 import v215, v217, W, R3  # noqa: E402

KEYS = ("survived", "lifespan", "onsetE", "winters_reached", "winters_survived", "past_last_winter", "aut_endE",
        "meals_in", "meals_out", "auts", "wins", "L")
ok_all = True


def say(name, ok, msg=""):
    global ok_all
    ok_all &= bool(ok)
    print(("PASS " if ok else "FAIL ") + name, msg, flush=True)


# C1
for arm, src in (("FROZEN", v215.OUT), ("RULE", v215.OUT), ("FREE", v215.OUT), ("ANTIC2", v217.OUT),
                 ("ANTIC2R", v217.OUT)):
    v220.set_condition("W")
    v215.configure(1, "W")
    net, mem, rule = v220.load(arm, 1)
    rows = [json.loads(x) for x in (src / "test" / f"W_{arm}_1.jsonl").read_text().splitlines()[:3]]
    same = True
    for r in rows:
        m = v220.life(net, mem, rule, r["land"])
        same &= all(m[k] == r[k] for k in KEYS)
        if "h_by_phase" in r:
            same &= all(abs(m["h_by_phase"][k] - r["h_by_phase"][k]) < 1e-12 for k in r["h_by_phase"])
    say(f"C1 {arm} reproduces saved W rows (lands {[r['land'] for r in rows]})", same)

# C2
v220.set_condition("LONG")
c_long = (v215.SEASON["L"], v215.AUT, v215.schedule is v220.BASE["schedule"], R3.regrowth())
v220.set_condition("SHORT")
c_short = (v215.SEASON["L"], v215.AUT)
v220.set_condition("SPARSE")
c_sparse = R3.regrowth()
v220.set_condition("THREE")
c_three = v215.schedule is v220.schedule_three
v220.set_condition("W")
base = (v215.SEASON["L"], v215.AUT, v215.schedule is v220.BASE["schedule"], R3.regrowth() == v220.BASE["regrowth"]())
R0 = v220.BASE["regrowth"]()
say("C2 conditions set and reset", c_long == (180, 200, True, R0) and c_short == (165, 100) and c_three
    and base == (165, 200, True, True), f"LONG {c_long} SHORT {c_short} SPARSE R {c_sparse} base {base}")

# C3
okc = True
for ls in v220.LANDS["THREE"]:
    auts, wins = v220.schedule_three(ls, "W", 165)
    w1, w2, w3 = wins
    okc &= 300 <= w1 <= 800 and w1 + 565 <= w2 <= w1 + 865 and w2 + 565 <= w3 <= W.LIFE - 215
    okc &= auts == [w - 200 for w in wins]
say("C3 THREE schedules within the frozen bounds (50 lands)", okc)

# C4
v220.set_condition("SHORT")
v215.configure(1, "W")
w = W.World(W.make_land(992001), R3.regrowth())
a0 = w.auts[0]
okc = w.wins[0] - a0 == 100 and abs(w.season(a0) - 0.01) < 1e-12 and w.season(a0 + 99) == 1.0 and w.season(a0 + 100) == 0
v215.configure(1, "W", probe="AO")
w_ao = W.World(W.make_land(992001), R3.regrowth())
v215.configure(1, "W", probe="WO")
w_wo = W.World(W.make_land(992001), R3.regrowth())
okc &= w_ao.wins == [] and len(w_ao.auts) == 2 and w_wo.auts == [] and len(w_wo.wins) == 2
say("C4 SHORT autumns of 100 steps; probes", okc, f"auts {w.auts} wins {w.wins}")
v220.set_condition("W")

# C5
say("C5 SPARSE R", c_sparse == int(round(1.5 * R0)), f"R {R0} -> {c_sparse}")

# C6
for cond in v220.CONDS:
    for arm in ("FROZEN", "RULE", "FREE", "ANTIC2", "ANTIC2R"):
        v220.set_condition(cond)
        v215.configure(2, "W", probe=cond.split("-")[1] if "-" in cond else None)
        net, mem, rule = v220.load(arm, 2)
        m = v220.life(net, mem, rule, v220.LANDS[cond][0])
        good = m["L"] == (180 if cond == "LONG" else 165) and len(m["wins"]) == (0 if cond == "SHORT-AO" else 3 if cond == "THREE" else 2)
        good &= m["R"] == (c_sparse if cond == "SPARSE" else R0)
        say(f"C6 smoke {cond} {arm}", good, f"lifespan {m['lifespan']} onsetE {m['onsetE']} past {m['past_last_winter']}")
v220.set_condition("W")
print("ALL PASS" if ok_all else "SOME FAIL")
