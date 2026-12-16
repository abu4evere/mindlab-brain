"""Exploratory (the creator's question, 16 Dec 2026; not SHAPE-1 data): the 1D line bent into a ring of 200 places.
ORACLE, RANDOM and the parent script on the 50 pilot lands, as the pilot. No walls (a ring with two walls is cut)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lands  # noqa: E402

lands.KINDS = lands.KINDS + ("RING",)
ring = np.full((200, 2), -1, np.int32)
for p in range(200):
    ring[p] = [(p - 1) % 200, (p + 1) % 200]
lands.GRAPHS["RING"] = ring
lands.WALL_SHARE = 0.0
import shape1  # noqa: E402

tr = shape1.gc.Trainer(shape1.gc.init_params(1), K=30)
out = {}
for m in ("oracle", "random", "parent"):
    lv = shape1.lives(tr, "RING", lands.PILOT_LANDS, m)
    out[m] = float(np.mean([x["survived"] for x in lv]))
st = lands.stats("RING")
print("RING survival", out, "stats", {k: round(v, 2) for k, v in st.items()})
(HERE / "output" / "pilot" / "explore_ring.json").write_text(json.dumps({"survival": out, "stats": st}))
