"""Inside Bob (the creator's idea, 3 Dec 2026): live one of Bob's lives from the inside. Read-only for every study.

Two ways, on the same land, in W3r's world (colours dealt anew on the land; W3n's HR body with both reflexes):
  play:   another mind (Claude) gets only what Bob gets: the remembered map as colours (never what a colour means),
          the 3 x 3 view writing into it, the body's numbers and what the body felt (blocked, fed, rested). It gives
          moves; the body's sleep and hunger reflexes act exactly as in Bob's life.
  record: Bob (W3r's RM kept copy) lives the same land; every step's inside is saved: his map as his meaning table
          predicts it, his drive levels, his value map, his move probabilities, and when a reflex took over.

  python inside_bob.py new LAND                -> starts a play life (viewer/inside/play_LAND.pkl), prints the view
  python inside_bob.py do LAND "CMD; CMD; ..." -> runs commands until one is done or something surprising happens
  python inside_bob.py record LAND SEED        -> viewer/inside/bob_LAND_SEED.json
Commands: n|s|e|w [k] (move k steps), go X Y (walk there through what I believe is open), stay k, wait k (stay while
a reflex leads, at most k), wall C / nowall C (my belief: colour C blocks), note TEXT (my thought, kept in the log),
view, ages (how long since each remembered cell was seen).
"""
from __future__ import annotations

import json
import pickle
import string
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "workbench" / "W3r"))
import w3r  # noqa: E402  (W3r's chain: the numerical settings before numpy loads)
import numpy as np  # noqa: E402
from w3r import w3k, w3m, W  # noqa: E402

R3 = w3k.R3
OUT = ROOT / "viewer" / "inside"
DIRS = {"n": 0, "s": 1, "e": 2, "w": 3}
LETTER = " ABCDEFG"                                   # colour code 1..7 -> a letter; 0 is floor (or never seen)
DIG = string.digits + string.ascii_lowercase


def setup(seed=1):
    w3r.configure("RM", seed)                         # W3r's RM: the world, the meaning table, the HR body (reflexes on)
    return R3.regrowth()


def start(ls):
    R = setup()
    w = W.World(W.make_land(ls), R)
    return {"w": w, "rfx": w3m.Reflex(), "walls": set(), "bumped": set(), "colours": set(), "log": [], "notes": []}


# --- what I see ---------------------------------------------------------------------------------------------------
def cell_char(S, x, y):
    w = S["w"]
    if (x, y) == w.pos:
        return "@"
    if not w.m_seen[y, x]:
        return "?"
    c = int(w.code_map()[y, x])
    return LETTER[c] if c else "."


def view(S):
    w = S["w"]
    rows = ["    " + "".join(f"{x % 10}" for x in range(W.N))]
    for y in range(W.N):
        rows.append(f"{y:>2}  " + "".join(cell_char(S, x, y) for x in range(W.N)))
    s, f, c = R3.levels(w, "D3")
    rfx = S["rfx"]
    lead = "sleep reflex leading" if rfx.on else "hunger reflex leading" if getattr(rfx, "hungry", False) else "me"
    rows.append(f"step {w.t}/{W.LIFE}  energy {w.E:.0f}/{W.EMAX}  tiredness {w.F:.0f}  "
                f"(hunger {s:.2f}, tired {f:.2f}, curiosity {c:.2f})  in control: {lead}")
    rows.append(f"my wall colours: {''.join(sorted(LETTER[c] for c in S['walls'])) or '-'}   "
                f"colours met: {''.join(sorted(LETTER[c] for c in S['colours'])) or '-'}")
    return "\n".join(rows)


def ages(S):
    w = S["w"]
    rows = []
    for y in range(W.N):
        r = ""
        for x in range(W.N):
            if (x, y) == w.pos:
                r += "@"
            elif not w.m_seen[y, x]:
                r += "?"
            else:
                a = (w.t - w.m_last[y, x]) // 100
                r += DIG[min(a, 35)]
        rows.append(f"{y:>2}  {r}")
    return "ages in hundreds of steps:\n" + "\n".join(rows)


# --- one step of the body -----------------------------------------------------------------------------------------
def body_step(S, mine):
    """My move goes through the body (the reflexes may take it); returns what the body felt."""
    w, rfx = S["w"], S["rfx"]
    cm = w.code_map()
    a = rfx.act(w, mine)
    here, E0, F0 = w.pos, w.E, w.F
    _, ate = w.step(a)
    dx, dy = W.MOVES[a]
    tgt = (here[0] + dx, here[1] + dy)
    felt = {"t": w.t, "mine": mine, "a": a, "led": a != mine or rfx.on or getattr(rfx, "hungry", False),
            "pos": list(w.pos), "E": w.E, "F": w.F, "ate": bool(ate)}
    if a != 4 and w.pos == here:
        felt["blocked"] = LETTER[int(cm[tgt[1], tgt[0]])] or "."
        S["bumped"].add(tgt)
    if ate:
        felt["fed_on"] = LETTER[int(cm[w.pos[1], w.pos[0]])] or "."
    if w.F < F0:
        felt["rested_on"] = LETTER[int(cm[w.pos[1], w.pos[0]])] or "."
    new = set(int(c) for c in np.unique(w.code_map()[w.m_seen]) if c) - S["colours"]
    if new:
        felt["new_colours"] = "".join(LETTER[c] for c in sorted(new))
        S["colours"] |= new
    S["log"].append(felt)
    return felt


def path_step(S, goal):
    """The first move toward goal through cells I believe open (unknown counts as open)."""
    w = S["w"]
    cm = w.code_map()

    def open_(c):
        x, y = c
        if not (0 <= x < W.N and 0 <= y < W.N) or c in S["bumped"]:
            return False
        return not (w.m_seen[y, x] and int(cm[y, x]) in S["walls"])
    if w.pos == goal:
        return None
    prev, q = {w.pos: None}, deque([w.pos])
    while q:
        c = q.popleft()
        if c == goal:
            break
        for a, (dx, dy) in enumerate(W.MOVES[:4]):
            n = (c[0] + dx, c[1] + dy)
            if n not in prev and open_(n):
                prev[n] = (c, a)
                q.append(n)
    if goal not in prev:
        return -1
    c = goal
    while prev[c][0] != w.pos:
        c = prev[c][0]
    return prev[c][1]


def describe(felt):
    bits = []
    if "blocked" in felt:
        bits.append(f"blocked by {felt['blocked']}")
    if felt["ate"]:
        bits.append(f"ate on {felt['fed_on']}")
    if "new_colours" in felt:
        bits.append(f"new colour {felt['new_colours']}")
    return ", ".join(bits)


def run(S, cmds):
    out = []
    w = S["w"]
    for raw in [c.strip() for c in cmds.split(";") if c.strip()]:
        if w.done():
            break
        p = raw.split()
        k, rest = p[0].lower(), p[1:]
        if k in ("wall", "nowall"):
            code = LETTER.index(rest[0].upper())
            (S["walls"].add if k == "wall" else S["walls"].discard)(code)
            out.append(f"[{raw}]")
            continue
        if k == "note":
            S["notes"].append({"t": w.t, "text": raw[5:]})
            out.append(f"[noted at step {w.t}]")
            continue
        if k == "view":
            continue
        if k == "ages":
            out.append(ages(S))
            continue
        n = int(rest[0]) if rest and k in (*DIRS, "stay", "wait") else 1
        goal = (int(rest[0]), int(rest[1])) if k == "go" else None
        steps, stop, led0 = 0, None, S["rfx"].on or getattr(S["rfx"], "hungry", False)
        ate = 0
        while not w.done() and steps < (200 if k == "go" else n):
            if k == "go":
                mv = path_step(S, goal)
                if mv is None:
                    stop = "arrived"
                    break
                if mv == -1:
                    stop = "no way I know of"
                    break
            elif k in DIRS:
                mv = DIRS[k]
            else:
                mv = 4
            E0 = w.E
            felt = body_step(S, mv)
            steps += 1
            ate += felt["ate"]
            led = S["rfx"].on or getattr(S["rfx"], "hungry", False)
            if k == "wait" and not led:
                stop = "the reflex let go"
                break
            if k != "wait" and led and not led0:
                stop = "a reflex took over" + (" (sleep)" if S["rfx"].on else " (hunger)")
                break
            if "blocked" in felt and k != "wait":
                stop = describe(felt)
                break
            if "new_colours" in felt:
                stop = describe(felt)
                break
            if w.E <= 60 < E0:
                stop = "energy fell to 60"
                break
        line = f"[{raw}] {steps} steps" + (f", ate {ate}x" if ate else "") + (f"; stopped: {stop}" if stop else "")
        out.append(line)
        if stop and stop not in ("arrived", "the reflex let go"):
            out.append("(the rest of the plan was dropped)")
            break
    if w.done():
        out.append("THE LIFE IS OVER: " + ("died, energy 0" if w.dead else "survived to the end"))
    return "\n".join(out)


def save(S, ls):
    OUT.mkdir(exist_ok=True)
    (OUT / f"play_{ls}.pkl").write_bytes(pickle.dumps(S))
    rec = {"land": ls, "log": S["log"], "notes": S["notes"], "walls_believed": sorted(S["walls"]),
           "over": S["w"].done(), "dead": S["w"].dead, "lifespan": S["w"].t,
           "moves": [[int(e[0]), int(e[1]), [int(e[2][0]), int(e[2][1])]] for e in S["w"].events] if S["w"].done() else None}
    (OUT / f"play_{ls}.json").write_text(json.dumps(rec, separators=(",", ":")))


def load(ls):
    setup()
    return pickle.loads((OUT / f"play_{ls}.pkl").read_bytes())


# --- Bob's own life, recorded from the inside ---------------------------------------------------------------------
def record(ls, seed):
    R = setup(seed)
    net = w3k.load_npz(ROOT / "workbench" / "W3r" / "output" / f"RM_CS_{seed}.npz", seed)
    land = W.make_land(ls)
    rng = np.random.default_rng(ls)                  # the test's generator for this land
    w, rfx = W.World(land, R), w3m.Reflex()
    N, steps = W.N, []
    while not w.done():
        m, lev = w.obs_map(), R3.levels(w, "D3")
        fw = net.plan(m[None], np.asarray(lev, float)[None])
        v = fw[5].max(1).reshape(N, N)
        mine, pi, _ = net.act(m, lev, w.pos, rng)
        a = rfx.act(w, mine)
        open_ = ~w.m_wall | ~w.m_seen
        lo, hi = float(v[open_].min()), float(v[open_].max())
        q = np.clip(((v - lo) / (hi - lo + 1e-9) * 35).round().astype(int), 0, 35)
        cm = w.code_map()
        here, F0 = w.pos, w.F
        _, ate = w.step(a)
        steps.append({
            "t": w.t, "p": list(here), "pa": list(w.pos), "E": round(w.E, 1), "F": round(w.F, 1), "mine": int(mine), "a": int(a),
            "led": bool(a != mine or rfx.on or getattr(rfx, "hungry", False)),
            "lev": [round(float(x), 3) for x in lev], "pi": [round(float(x), 3) for x in pi],
            "v": "".join(DIG[q[y, x]] for y in range(N) for x in range(N)),
            "wall_p": [round(float(x), 2) for x in m[W.CH_WALL].ravel()],
            "food_p": [round(float(x), 2) for x in m[W.CH_FOOD].ravel()],
            "shel_p": [round(float(x), 2) for x in m[W.CH_SHELTER].ravel()],
            "seen": "".join("1" if s else "0" for s in w.m_seen.ravel()),
            "colours": "".join(LETTER[int(c)] if c else "." for c in cm.ravel()),
            "table": [[round(float(x), 2) for x in r] for r in w.mod.pred()],
            "ate": bool(ate), "blocked": a != 4 and w.pos == here, "rested": w.F < F0,
        })
    truth = {"walls": "".join("1" if x else "0" for x in land["walls"].ravel()), "shelter": list(land["shelter"]),
             "colours": {k: LETTER[w3r.code_of(r)] for k, r in zip(("wall", "food", "shelter"), w.codes())}}
    truth["moves"] = [[int(e[0]), int(e[1]), [int(e[2][0]), int(e[2][1])]] for e in w.events]
    rec = {"land": ls, "seed": seed, "lifespan": w.t, "dead": w.dead, "truth": truth, "steps": steps}
    OUT.mkdir(exist_ok=True)
    (OUT / f"bob_{ls}_{seed}.json").write_text(json.dumps(rec, separators=(",", ":")))
    print("Bob", "died at step" if w.dead else "survived", w.t)


if __name__ == "__main__":
    cmd, ls = sys.argv[1], int(sys.argv[2])
    if cmd == "new":
        S = start(ls)
        S["colours"] = set(int(c) for c in np.unique(S["w"].code_map()[S["w"].m_seen]) if c)
        save(S, ls)
        print(view(S))
    elif cmd == "do":
        S = load(ls)
        print(run(S, sys.argv[3]))
        save(S, ls)
        print(view(S))
    elif cmd == "record":
        record(ls, int(sys.argv[3]))
