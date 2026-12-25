"""Look 23 (25 Dec 2026, night): he knows a place again at first glance. (glance.py, build_core.py). It follows look 22: his old rule was still in him, but when he came home he took it out too late.
The fly's cells, 48 OTHER old Bobs (4048-4095; used in earlier tests, never in looks 21 and 22). Not a test, no rule for pass or fail.
  python glance_look.py run [workers]
  python glance_look.py show

The same two roads as in look 22, from a Bob who grew up at home (3,000 steps):
  MOVES    other walls and the other rule for 6,000 steps, then 1,000 at home again
  TURNED   his own walls, the rule at home is turned for 3,000 steps; then it is turned back, 1,000 steps
today; REVISE and SEPARATE as in look 22 (so look 22 is also lived again by other Bobs)
REVISE g, SEPARATE g    the same with the glance: which of the places he knows this is, he judges by what he sees in this moment, not by an average of the last moments. And where a rule fails he stops trusting it there and in the places he saw in the last 100 moments, not everywhere
told                    (mark) we tell him which of two rules holds
told, still             (mark, MOVES only) told, and from the day he moves his senses part and in-and-out part stop learning: is that where the rest of the forgetting sits?
random                  (mark) random moves, only hunger and deaths
SETTINGS (Bobs 4000-4005, no exam, no hunger read; offline_out.txt, first_out.txt): averaging 0.2 a moment, a new place when further than 1.2, as in look 22; the glance is this one moment (not a short average); a place counts as known after 30 moments. With this the first moment home was recognised as home in 6 of 6; in the lives, four of six Bobs took the old rule out within one step of coming home (before: 3 to 7 steps, or 50 to 100). One Bob (4003) never makes a second rule after moving.
GUESSES (25 Dec, 04:30, before the first exam). The glance minus without, SEPARATE and REVISE alike:
  MOVES: home after 3,000 away +30, after 6,000 +28 (clearly above 0: 80%); so about 35 to 40, below told (50 to 53): 75%. The new house: 0. Hunger in the first 1,000 steps home again: 2 lower (60%).
  TURNED: no difference anywhere, less than 8 apart (65%); if there is one, a little worse, because with one room as several places he learns more slowly where a rule holds.
  Look 22 again with other Bobs: REVISE better than SEPARATE after 1,000 turned steps (80%), SEPARATE better 300 steps after it turned back (95%).
  Told, still minus told: home after 6,000 away +12 (above 0: 65%); the new house after 3,000: 5 lower."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import glance as G

K = G.K
OUT, H = G.HERE.parents[1] / "output" / "glance", K.H
WAYS, SEEDS = ("today", "revise", "separate", "revise g", "separate g", "told", "told, still", "random"), range(4048, 4096)
NAMES = {"moves": ("home, before the change", "home, 1,000 away", "there, 1,000", "home, 3,000 away", "there, 3,000", "home, 6,000 away", "there, 6,000", "home, 1,000 steps after he came back"),
         "turned": ("turned rule, after 300", "turned rule, after 1,000", "turned rule, after 3,000", "turned back, after 100", "turned back, after 300", "turned back, after 1,000")}
LIVED = {"moves": ("there, first 1,000", "there, 1,000 to 3,000", "there, 3,000 to 6,000", "home again, first 200", "home again, 1,000"), "turned": ("turned, first 1,000", "turned, 3,000", "turned back, first 200", "turned back, 1,000")}


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def file(way, road, seed):
    return OUT / f"{way.replace(', ', '_').replace(' ', '_')}_{road}_{seed}.json"


def life(way, road, seed):
    p = file(way, road, seed)
    if p.exists():
        return
    if way == "random":
        L = K.M.X.Life(seed, "random")
        look, good = L.houses[0]
        L.houses = (*L.houses, (look, 1 - good))
    else:
        L = G.bob(seed, way.split(" g")[0].split(",")[0], int(way.endswith(" g")))
    ex, lived = {}, {}
    exam = (lambda name, h: ex.__setitem__(name, L.test_in(h).tolist())) if way != "random" else (lambda name, h: None)
    keep = lambda name, x: lived.__setitem__(name, [100 * x[:, 0].mean(), x[:, 1].sum()])
    L.go((K.HOME,), 0, 3_000)
    if road == "moves":
        exam("home, before the change", K.HOME)
        if way == "told, still":
            G.still(L)
        x = []
        for n in range(6):
            x.append(L.go((K.MOVED,), 1, 1_000))
            if n in (0, 2, 5):
                exam(f"home, {n + 1},000 away", K.HOME), exam(f"there, {n + 1},000", K.MOVED)
        keep("there, first 1,000", x[0]), keep("there, 1,000 to 3,000", np.concatenate(x[1:3])), keep("there, 3,000 to 6,000", np.concatenate(x[3:]))
        b = L.go((K.HOME,), 0, 1_000)
        exam("home, 1,000 steps after he came back", K.HOME)
        keep("home again, first 200", b[:200]), keep("home again, 1,000", b)
    else:
        x, b = [], []
        for n, k in ((300, "300"), (700, "1,000"), (2_000, "3,000")):
            x.append(L.go((K.TURNED,), 1, n))
            exam(f"turned rule, after {k}", K.TURNED)
        for n, k in ((100, "100"), (200, "300"), (700, "1,000")):
            b.append(L.go((K.HOME,), 0, n))
            exam(f"turned back, after {k}", K.HOME)
        x, b = np.concatenate(x), np.concatenate(b)
        keep("turned, first 1,000", x[:1_000]), keep("turned, 3,000", x), keep("turned back, first 200", b[:200]), keep("turned back, 1,000", b)
    o = {"exams": ex, "lived": lived} | ({"notes": L.notes().tolist(), "now": L.now().tolist()} if way != "random" else {})
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, r, s) for s in SEEDS for r in NAMES for w in WAYS if not (w == "told, still" and r == "turned") and not file(w, r, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    ok = lambda x: H.show(H.interval(x))
    for r in NAMES:
        who = [w for w in WAYS if not (w == "told, still" and r == "turned")]
        D = {w: [json.loads(file(w, r, s).read_text()) for s in SEEDS] for w in who}
        bites = lambda w, n: np.array([d["exams"][n] for d in D[w]])                                              # Bob, room: 1 good 0 bad -1 none, steps, rule
        bobs = [w for w in who if w != "random"]
        E = {(w, n): 100 * ((bites(w, n)[..., 0] == 1).mean(1) - (bites(w, n)[..., 0] == 0).mean(1)) for w in bobs for n in NAMES[r]}
        for i, q in ((0, "hunger, "), (1, "deaths, ")):
            E |= {(w, q + n): np.array([d["lived"][n][i] for d in D[w]], float) for w in who for n in LIVED[r]}
        rows = [*NAMES[r], *(q + n for q in ("hunger, ", "deaths, ") for n in LIVED[r])]
        for title, minus in (("", {}), (", minus today", {w: "today" for w in bobs[1:]}), (", the glance minus without", {"revise g": "revise", "separate g": "separate"}), (", minus told", {"revise g": "told", "separate g": "told"}), (", SEPARATE minus REVISE; told, still minus told", {"separate": "revise", "separate g": "revise g", "told, still": "told"})):
            cols = [w for w in who if not minus or w in minus]
            print(f"\n{r.upper() + ': 48 other old Bobs' + title:62s}" + "".join(f"{w:22s}" for w in cols))
            for n in rows:
                print(f"{n:62s}" + "".join(f"{ok(E[w, n] - (E[minus[w], n] if minus else 0)) if (w, n) in E else '-':22s}" for w in cols))
        print("\nAt the first bite of the exam: which rule spoke, % rule 0 (the one he was born with) | steps to the bite, middle")
        for n in NAMES[r]:
            print(f"{n:62s}" + "".join(f"{f'{100 * (bites(w, n)[..., 2] == 0).mean():.0f}% | {np.median(bites(w, n)[..., 1]):.0f}':22s}" for w in bobs))
        t0, t1 = 3_000, 9_000 if r == "moves" else 6_000
        print("rules at the end, places; false alarms while he grew up; first new or changed rule after the change (steps, middle); first time rule 0 speaks after the return (steps, middle; share of Bobs within 10)")
        for w in who:
            if w.startswith(("revise", "separate")):
                N = [np.array(d["notes"], int).reshape(-1, 4) for d in D[w]]
                first = [min([x[0] - t0 for x in M if x[0] >= t0 and x[1] in (2, 3)] or [9_999]) for M in N]
                back = []
                for M in N:
                    use = 0
                    for x in M[M[:, 0] < t1]:
                        use = x[2] if x[1] != 5 else use
                    back.append(0 if use == 0 else min([x[0] - t1 for x in M if x[0] >= t1 and x[2] == 0 and x[1] != 5] or [9_999]))
                print(f"   {w:12s}{np.mean([d['now'][2] for d in D[w]]):.1f}, {np.mean([d['now'][3] for d in D[w]]):.1f}; {np.mean([(M[:, 0] < t0).sum() and np.isin(M[M[:, 0] < t0][:, 1], (2, 3)).sum() for M in N]):.2f}; {np.median(first):.0f}; {np.median(back):.0f}, {100 * np.mean(np.array(back) <= 10):.0f}%")


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
