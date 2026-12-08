"""V2-12 checks before data (questions.md, "Checks before data"). python checks_v212.py -> checks_v212.log"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
TMP = Path(tempfile.mkdtemp(prefix="v212chk_"))
os.environ["V212_OUT"] = str(TMP)
sys.path.insert(0, str(HERE))
import v212  # noqa: E402
import numpy as np  # noqa: E402
from v212 import v29, W, R3, w3r  # noqa: E402

LOG = []


def report(name, ok, detail=""):
    LOG.append(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(LOG[-1], flush=True)


def nets_equal(a, b):
    return all(np.array_equal(a.p[k], b.p[k]) for k in a.p)


# 1. STALE without tiles = V2-9's FREE, bit for bit (short stretch)
v29.OUT = TMP / "v29"
v29.OUT.mkdir()
v29.train("FREE", 1, steps=4000)
with np.load(v29.OUT / "net_FREE_1.npz") as z:
    ref = {k: z[k].copy() for k in z.files}
v212.CFG.update(tiles=False, train_seed=v29.V29_SEED, train_base=80_000_000, k=json.loads(
    (HERE / "output" / "calib.json").read_text())["k"])
net = v212.train("STALE", 1, steps=4000)
report("1 STALE (no tiles) = V2-9 FREE, 4,000 steps", all(np.array_equal(net.p[k], ref[k]) for k in ref))

# 2. every curiosity weight 0 -> all learning arms identical
v212.CFG.update(tiles=True, train_seed=v212.V212_SEED, train_base=v212.TRAIN_BASE, weight=0.0)
outs = {}
np.savez_compressed(TMP / "lpseq_LP_2.npz", lp=np.ones(5000))
for arm in ("STALE", "LP", "BOTH", "ERROR", "SHAM-LP"):
    outs[arm] = v212.train(arm, 1, steps=3000, tag="")
same = all(nets_equal(outs["STALE"], outs[a]) for a in outs)
report("2 weight 0: STALE = LP = BOTH = ERROR = SHAM-LP, 3,000 steps", same)
v212.CFG["weight"] = 1.0

# 3. tiles: noise 50/50, puzzle always blocks, colours, connectivity
v212.configure(1, "PN", bumps=False)
codes_ok = conn_ok = True
for ls in range(995001, 995201):
    land = W.make_land(ls)
    lay = v212.pn_layout(land)
    used = {w3r.code_of(r) for r in w3r.w3o.codes_for(ls)}
    codes_ok &= lay["pc"] not in used and lay["nc"] not in used and lay["pc"] != lay["nc"] and 0 not in (lay["pc"], lay["nc"])
    walls = land["walls"].copy()
    for x, y in lay["puz"] | lay["noise"]:
        walls[y, x] = True
    conn_ok &= bool(W._connected(walls)) and len(lay["puz"]) == 6 and len(lay["noise"]) == 6
report("3a colours never wall/food/shelter or each other (200 lands)", codes_ok)
report("3b open land connected with tiles as walls; 6 + 6 tiles", conn_ok)


def attempts(kind, n):
    land = W.make_land(995001)
    w = W.World(land, R3.regrowth())
    cells = sorted(w.lay[kind])
    opens = 0
    for i in range(n):
        tx, ty = cells[i % len(cells)]
        for a, (dx, dy) in enumerate(W.MOVES[:4]):
            sx, sy = tx - dx, ty - dy
            if not w.walls[sy, sx]:
                break
        w.pos, w.E, w.F, w.dead = (sx, sy), 150.0, 0.0, False
        w.t = 10
        w.step(a)
        opens += w.pos == (tx, ty)
    return opens / n


rn, rp = attempts("noise", 20000), attempts("puz", 2000)
report("3c noise tiles open 50% +/- 2% of 20,000 attempts", abs(rn - 0.5) <= 0.02, f"{rn:.4f}")
report("3d puzzle tiles always block (2,000 attempts)", rp == 0.0, f"{rp:.4f}")

# 4. LP: near 0 on 50/50 events, rises then returns to 0 on a fixed outcome, past events only
rng = np.random.default_rng(1)
c = v212.Curio()
pos = neg = 0
lps = []
for i in range(400):
    p = pos / (pos + neg) if pos + neg else 0.0
    y = float(rng.random() < 0.5)
    lp = c.event(("T", 9, 0), abs(y - p))
    if i >= 20:
        lps.append(lp)
    pos, neg = pos + y, neg + (1 - y)
report("4a LP on 50/50 events: mean after 20 events < 0.01", float(np.mean(lps)) < 0.01, f"{np.mean(lps):.4f}")
c = v212.Curio()
seq = [c.event(("T", 8, 0), abs(1.0 - (0.0 if i == 0 else 1.0))) for i in range(200)]
report("4b LP on a fixed outcome rises then returns to 0", max(seq) > 0.3 and seq[-1] == 0.0,
       f"max {max(seq):.3f}, last {seq[-1]:.3f}")

# 5. yoked SHAM applies the sequence; determinism
term, _ = v212.curiosity("SHAM-LP", 0.0, (0.5, 0.5, 0.5, 0.5), v212.CFG["k"], 7, np.arange(100.0))
report("5a SHAM-LP term = the yoked sequence at the step", term == 7.0)
a1 = v212.train("LP", 3, steps=2500)
a2 = v212.train("LP", 3, steps=2500)
report("5b determinism: LP seed 3, 2,500 steps twice", nets_equal(a1, a2))

ok = all(x.startswith("PASS") for x in LOG)
LOG.append(f"All: {'PASS' if ok else 'FAIL'} ({sum(x.startswith('PASS') for x in LOG)}/{len(LOG)})")
(HERE / "checks_v212.log").write_text("\n".join(LOG) + "\n")
print(LOG[-1])
