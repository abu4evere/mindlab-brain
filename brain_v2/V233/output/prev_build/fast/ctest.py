"""ctest: V2-23's tests (v223.test, i.e. V2-20's test life) with the whole life in C++ (lifecore). The same lands,
conditions, clamps and random streams as the Python; the same rows in the same files.
  python ctest.py ARM SEED COND [CLAMP]   -> brain_v2/V223/output/test/{COND}_{ARM}{-CLAMP}_{SEED}.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, v220, W, R3, machine  # noqa: E402
import lifecore  # noqa: E402


def ctest(arm, seed, cond, clamp=None, out=None, lands=None):
    out = out or v223.OUT
    v220.set_condition("W" if cond == "W" else cond)
    probe = cond.split("-")[1] if "-" in cond else None
    v215.configure(seed, "W", probe=probe)
    net, mem = v223.load(arm, seed, out, clamp)
    taus = v223.CFG["taus"]
    swap_from = list(taus).index(100.0) if v223.CFG["swap"] else -1
    tr = lifecore.Trainer(net, mem.w, mem.vbar, taus, v223.CFG["scale"], np.random.default_rng(0), 0,
                          mem_learn=False, bumps=False)
    tr.set_mem(mem.w, mem.vbar, swap_from)
    d = out / "test"
    d.mkdir(parents=True, exist_ok=True)
    tag = arm if clamp is None else (f"{arm}-swap" if clamp == "swap" else f"{arm}-no{clamp}")
    path = d / f"{cond}_{tag}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    node = machine()["node"]
    with open(path, "a") as f:
        for ls in (lands or v223.LANDS[cond]):
            if ls in done:
                continue
            tr.start(W.World(W.make_land(ls), R3.regrowth()))
            tr.set_rng(np.random.default_rng(ls))
            m = tr.test_life(True)
            m.update({"land": ls, "arm": tag, "seed": seed, "cond": cond, "machine": node})
            f.write(json.dumps(m) + "\n")
            f.flush()
    v220.set_condition("W")
    v223.CFG["swap"] = False
    print("test", cond, tag, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    ctest(a[1], int(a[2]), a[3], a[4] if len(a) > 4 else None)
