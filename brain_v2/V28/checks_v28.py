"""V2-8's checks before data (questions.md, "Checks before data"; all must pass). Short schedules (3,000 steps, the
parent fading by 1,500), in a scratch folder.
  1 zero check: ZERO (DriveVIN, no bumps, through v28's configure) trains W3r's RM bit for bit
  2 the bump rule on W3r's world is W3p's rule: applied to W3n's world, it trains W3p's MBb bit for bit
  3 BEST: bump lessons happen while training only, balanced; NOBUMP: none
  4 determinism, and resume (paused at 1,500 and resumed = unbroken)
  5 the test path loads a MoveVIN kept copy into V2-7's battery and walks (one land)
  python checks_v28.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v28  # noqa: E402
import numpy as np  # noqa: E402
from v28 import w3k, w3m, w3n, w3p, w3r, W, B  # noqa: E402

R = w3k.R3.regrowth()
w3k.CS_WINDOW, w3k.CS_START = 400, 200          # the kept copy's window, shortened for 3,000 steps (as W3r's checks)
TMP = HERE / "tmp_checks"
OK = []


def check(name, cond, detail=""):
    OK.append(bool(cond))
    print(f"{name}: {'PASS' if cond else 'FAIL'} {detail}", flush=True)


def fresh():
    shutil.rmtree(TMP, ignore_errors=True)
    TMP.mkdir()
    v28.set_out(TMP)
    w3k.w3b.OUT = w3k.w3i.OUT = TMP


def short(run):
    w3k.RUNS[run] = {"steps": 3000, "fade": 1500}


def same(a, b):
    return set(a.p) == set(b.p) and all(np.array_equal(a.p[k], b.p[k]) for k in a.p)


fresh()
short("RM")
w3r.configure("RM", 1)
B.DriveVIN = v28.DRIVE
a, _, _ = w3m.train_net_w3m("RM", 1, 3000, R, hours=1.0)
fresh()
v28.configure("ZERO", 1)
b, _, _ = w3m.train_net_w3m("RM", 1, 3000, R, hours=1.0)
check("1 ZERO through v28 = W3r's RM training, bit for bit (3,000 steps)", same(a, b))

fresh()
short("MBb")
w3p.configure("MBb", 2)
a, _, _ = w3m.train_net_w3m("MBb", 2, 3000, R, hours=1.0)
n_w3p = w3p.LEARN["steps"]
fresh()
w3p.configure("MBb", 2)
W.World = v28.make_bump_world(w3n.CheapWorld)
w3p.LEARN["steps"] = 0
b, _, _ = w3m.train_net_w3m("MBb", 2, 3000, R, hours=1.0)
check("2 v28's bump rule on W3n's world = W3p's MBb training, bit for bit", same(a, b) and w3p.LEARN["steps"] > 0,
      f"(lesson batches {w3p.LEARN['steps']})")

fresh()
short("RM")
v28.configure("BEST", 3)
w3p.LEARN["steps"] = 0
init = B.DriveVIN(3, fixed_map=False).p["Wp"].copy()
v28.configure("BEST", 3)
w3p.LEARN["steps"] = 0
best, _, _ = w3m.train_net_w3m("RM", 3, 3000, R, hours=1.0)
nb = w3p.LEARN["steps"]
ok3 = nb > 0 and not w3p.LEARN["on"] and w3p.LEARN["balanced"] and type(best).__name__ == "BumpVIN"
ok3 &= not np.array_equal(best.p["Wp"], init)
v28.configure("NOBUMP", 3)
w3p.LEARN["steps"] = 0
nob, _, _ = w3m.train_net_w3m("RM", 3, 3000, R, hours=1.0)
ok3 &= w3p.LEARN["steps"] == 0 and type(nob).__name__ == "MoveVIN"
check("3 BEST learns from balanced bumps while training only; NOBUMP has no bump lessons", ok3,
      f"(BEST lesson batches {nb}; NOBUMP {w3p.LEARN['steps']})")

v28.configure("BEST", 3)
again, _, _ = w3m.train_net_w3m("RM", 3, 3000, R, hours=1.0)
v28.configure("BEST", 3)
_, q, _ = w3m.train_net_w3m("RM", 3, 3000, R, hours=1.0, pause_after=1500)
v28.configure("BEST", 3)
resumed, _, _ = w3m.train_net_w3m("RM", 3, 3000, R, hours=1.0, state=q)
check("4 determinism (BEST twice) and resume (paused and resumed = unbroken)", same(best, again) and same(best, resumed))

np.savez(TMP / "BEST_CS_3.npz", **best.p)
v28.OUT = TMP
net = v28.load_moving("BEST", 3)
sys.path.insert(0, str(v28.MIND / "brain_v2" / "V27"))
import v27  # noqa: E402
v27.setup("RMW", "RM", 3)
v27.G["agent"], v27.G["net"] = "BEST", net
ls, c = next((x, v27.T.detour_case(x, v27.G["R"], 5, 4)) for x in v27.T.TEST_LANDS if v27.T.detour_case(x, v27.G["R"], 5, 4))
w = v27.known(ls, food_patch=c[0])
w.pos = c[1]
out, path, _ = v27.walk(w, W.block_cells(w.patches[c[0]]), 3 * c[2], v27.HUNGRY, False, v27.case_rng(ls, 1, 1))
check("5 a MoveVIN kept copy loads and walks in V2-7's battery (W3r's world)", type(net).__name__ == "MoveVIN" and len(path) > 1,
      f"({out}, {len(path) - 1} steps)")
shutil.rmtree(TMP, ignore_errors=True)
print("All:", "PASS" if all(OK) else "FAIL", f"({sum(OK)}/{len(OK)})")
