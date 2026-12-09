"""V2-13 checks before data (questions.md). python checks_v213.py -> checks_v213.log"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
TMP = Path(tempfile.mkdtemp(prefix="v213chk_"))
os.environ["V212_OUT"] = str(TMP)
sys.path.insert(0, str(HERE))
import v213  # noqa: E402
import json  # noqa: E402
import numpy as np  # noqa: E402
v212 = v213.v212
LOG = []


def report(name, ok, detail=""):
    LOG.append(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(LOG[-1], flush=True)


# 1. fixed outcome: pays once, then 0 forever
c = v212.Curio()
seq = [c.event(("T", 8, 0), 1.0 if i == 0 else 0.0) for i in range(5000)]
paid = [r for r in seq if r > 0]
report("1 fixed outcome: pays once, then 0 for 5,000 events", len(paid) == 1 and sum(seq[10:]) == 0.0,
       f"payments {len(paid)}, total {sum(seq):.3f}")

# 2. 50/50 events: total over 1,000 events stays below the first record
rng = np.random.default_rng(3)
ok, worst = True, 0.0
for trial in range(200):
    c = v212.Curio()
    pos = neg = 0
    tot, first = 0.0, None
    for i in range(1000):
        p = pos / (pos + neg) if pos + neg else 0.0
        y = float(rng.random() < 0.5)
        tot += c.event(("T", 9, 0), abs(y - p))
        if first is None and c.s[("T", 9, 0)]["rec"] is not None:
            first = c.s[("T", 9, 0)]["rec"]
        pos, neg = pos + y, neg + (1 - y)
    ok &= tot <= first + 1e-12
    worst = max(worst, tot - first)
report("2 50/50 events: total over 1,000 events <= first record (200 trials)", ok, f"max excess {worst:.4f}")

# 3. weight 0: LP-R = STALE ; 4. determinism and the yoke
v212.CFG.update(k=json.loads((HERE / "output" / "calib.json").read_text())["k"], weight=0.0)
a = v212.train("STALE", 1, steps=3000)
b = v212.train("LP", 1, steps=3000)
report("3 weight 0: LP-R = STALE, 3,000 steps", all(np.array_equal(a.p[k], b.p[k]) for k in a.p))
v212.CFG["weight"] = 1.0
x1 = v212.train("LP", 2, steps=2500)
x2 = v212.train("LP", 2, steps=2500)
report("4a determinism: LP-R seed 2, 2,500 steps twice", all(np.array_equal(x1.p[k], x2.p[k]) for k in x1.p))
term, _ = v212.curiosity("SHAM-LP", 0.0, (0.5, 0.5, 0.5, 0.5), v212.CFG["k"], 11, np.arange(100.0))
report("4b SHAM-R term = the yoked sequence at the step", term == 11.0)

ok = all(x.startswith("PASS") for x in LOG)
LOG.append(f"All: {'PASS' if ok else 'FAIL'} ({sum(x.startswith('PASS') for x in LOG)}/{len(LOG)})")
(HERE / "checks_v213.log").write_text("\n".join(LOG) + "\n")
print(LOG[-1])
