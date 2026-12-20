"""V2-35 gate 1 diagnosis (read-only; changes no frozen rule): at L = 165 on the 50 pilot lands, the eye-matched informed
script (a) as built, scored by V2-15's own measure ("past the last winter") beside the gate's; (b) the same script that
stays still in winter when it remembers no full food (CC2's oracle stays when no food is full anywhere).
    python diag_gate1.py   -> output/gates/diag_gate1.json
"""
import ctypes
import json

import numpy as np

import v235
from v235 import W, R3, lib, OUT, v215


def life(ls, fill, mode):
    tr = v235.trainer(v235.clean_net(1, "FROZEN"), "FROZEN", np.random.default_rng(ls), 1, learn=False)
    pw = W.World(W.make_land(ls), R3.regrowth())
    tr.start(pw)
    wins, L = list(pw.wins), int(pw.L)
    r = ctypes.c_int(0)
    onset = []
    while True:
        s = tr.state()
        t, E, dead = int(s[0]), float(s[1]), bool(s[4])
        if dead or t >= W.LIFE:
            break
        if t + 1 in wins:
            onset.append(E)
        tr.step(lib.tr_script_diag(tr.h, int(fill), ctypes.byref(r), int(mode)))
    s = tr.state()
    t, dead = int(s[0]), bool(s[4])
    last = max(w0 + L for w0 in wins)
    return {"land": ls, "gate": bool((not dead) and t >= last), "v215": bool(t > last or (t == last and not dead)),
            "t": t, "onset": onset}


v235.L_WINTER["L"] = 165
out = {}
for name, fill, mode in (("INFORMED", 1, 0), ("INFORMED_STAY", 1, 1), ("INFORMED_FILL195", 1, 2), ("INFORMED_FILL195_STAY", 1, 3), ("HUNGRY", 0, 0), ("HUNGRY_STAY", 0, 1)):
    lives = []
    for ls in v215.PILOT_LANDS:
        v235.configure(1, "W")
        lives.append(life(ls, fill, mode))
    out[name] = {"gate_survival": float(np.mean([x["gate"] for x in lives])),
                 "v215_survival": float(np.mean([x["v215"] for x in lives])),
                 "first_onset": float(np.mean([x["onset"][0] for x in lives if x["onset"]]))}
    print(name, json.dumps(out[name]), flush=True)
(OUT / "gates" / "diag_gate1.json").write_text(json.dumps(out, indent=1))
