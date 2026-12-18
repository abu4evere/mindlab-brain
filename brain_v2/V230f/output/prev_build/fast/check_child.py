"""C++ step 5 check: BEST's childhood in C++ (cchild) against the Python recipe (v28 BEST through w3m.train_staged, with
the C++ planner installed so both plan with the same code). A short run with the parent fading inside it:
the lives (their lengths, events and replays), the update counts, and the final numbers.
    python check_child.py [STEPS] [FADE]        -> check_child_<host>.log
"""
from __future__ import annotations

import json
import socket
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import cchild  # noqa: E402
from cchild import v28, w3k, np  # noqa: E402
import bobcore  # noqa: E402
import brain_mv  # noqa: E402

STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 30_000
FADE = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000
SEED = 1
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def python_run(out):
    out.mkdir(parents=True, exist_ok=True)
    v28.set_out(out)
    v28.configure("BEST", SEED)
    bobcore.install(brain_mv.MoveVIN)
    w3k.RUNS["RM"] = {"steps": STEPS, "fade": FADE}
    v28.configure("BEST", SEED)
    w3k.CFG["cy_step"] = None
    t0 = time.time()
    with open(out / "py.log", "a") as log:
        net, state, fin = v28.w3m.train_net_w3m("RM", SEED, STEPS, w3k.R3.regrowth(), 99.0, log, None)
    return net.p, state, time.time() - t0


def main():
    w3k.cy_step_for = lambda s, r=None: None
    tmp = Path(tempfile.mkdtemp())
    p_py, st, t_py = python_run(tmp / "py")
    w3k.RUNS["RM"] = {"steps": STEPS, "fade": FADE}
    t0 = time.time()
    p_c = cchild.train(SEED, tmp / "c", name="C", steps=STEPS, fade=FADE, snaps=(), test_snaps=False)
    t_c = time.time() - t0
    lc = json.loads((tmp / "c" / f"C_{SEED}_lives.json").read_text())
    lp = st["lives_log"]
    n = min(len(lp), len(lc["lives"]))
    first_diff = next((i for i in range(n) if (lp[i]["t"], lp[i]["events"], lp[i]["replays"]) !=
                       (lc["lives"][i]["t"], lc["lives"][i]["events"], lc["lives"][i]["replays"])), None)
    dmax = max(float(np.abs(p_py[k] - p_c[k]).max()) for k in p_py)
    upd_py = {k: st["updates"].get(k, 0) for k in ("ac", "copy", "y", "replay")}
    say(f"C++ step 5 check on {socket.gethostname()}: BEST's childhood, seed {SEED}, {STEPS:,} steps, parent until "
        f"{FADE:,}")
    say(f"lives: Python {len(lp)}, C++ {len(lc['lives'])}; first life that differs (length, events, replays): "
        f"{first_diff}")
    say(f"updates: Python {upd_py}; C++ {lc['updates']}")
    say(f"final numbers: largest difference {dmax:.2e}")
    say(f"time: Python {t_py:.0f} s, C++ {t_c:.0f} s ({t_py / t_c:.1f}x)")
    ok = first_diff is None and len(lp) == len(lc["lives"]) and upd_py == lc["updates"] and dmax < 1e-6
    say("PASS" if ok else "FAIL (see the numbers above)")
    (HERE / f"check_child_{socket.gethostname()}.log").write_text("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
