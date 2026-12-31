"""The first count of stone_room_v1.md, written before its first Bob. Student's t over the Bobs, 95 of 100, each Bob against himself in the other room.
  python stone_room_show.py"""
import json

import numpy as np

from stone_room import BOBS, EACH, LONG, ROOMS, WHO, file

T = {24: 2.069, 23: 2.074, 22: 2.080, 12: 2.201, 6: 2.571, 4: 3.182, 3: 4.303}
LATE = (LONG - 2 * EACH, LONG - EACH, LONG)


def share(e, s, move):
    q = np.array(e[s], float)                                               # hunger x move
    return 100 * q[:, move].sum() / max(1.0, q.sum())


HABITS = {"takes": (0, 1, 3), "uses": (2, 3, 1), "takes, none ripe": (5, 6, 3)}                            # scene, the scene beside it, the move


def habit(r, which, when):
    a, b, move = HABITS[which]
    return float(np.mean([share(e, a, move) - share(e, b, move) for t, e in r["exams"] if t in when]))


def main():
    read = lambda w, room, i: json.loads(file(w, room, i).read_text())
    span = lambda v: (v.mean(), *(v.mean() + s * T.get(len(v), 2.07) * v.std(ddof=1) / len(v) ** .5 for s in (-1, 1)))
    say = lambda v: "{:+.1f} [{:+.1f}, {:+.1f}]".format(*span(np.asarray(v, float)))
    life = lambda r, k, a=0, b=LONG: sum(q[k] for q in r["life"][a // EACH:b // EACH])
    for w in WHO:
        N = [i for i in BOBS if all(file(w, room, i).exists() for room in ROOMS)]
        if len(N) < 3:
            print(w, len(N), "Bobs are whole yet")
            continue
        R = {room: [read(w, room, i) for i in N] for room in ROOMS}
        opened = np.array([life(r, "opened") for r in R["helps"]])
        print(f"\n{w}: {len(N)} practice Bobs. Hard fruits he opened in his life: middle {np.median(opened):.0f}, by Bob {sorted(opened.astype(int).tolist())}; three or more: {(opened >= 3).sum()} of {len(N)} -> the lesson {'came' if (opened >= 3).sum() * 2 >= len(N) else 'DID NOT COME: a no below says nothing about learning'}")
        yes = {}
        for which, word in (("takes", "he takes it up on purpose"), ("uses", "he knows what to do with it")):
            X = {room: np.array([habit(r, which, LATE) for r in R[room]]) for room in ROOMS}
            birth = np.array([habit(r, which, (2,)) for r in R["helps"]])
            lines = [("late, more than where it is useless", X["helps"] - X["useless"]), ("late, more than where as much is given", X["helps"] - X["given"]), ("late, more than at birth", X["helps"] - birth)]
            yes[which] = all(span(v)[1] > 0 for _, v in lines)
            print(f"  {word}: {'YES' if yes[which] else 'no'}   (late: helps {say(X['helps'])}, given {say(X['given'])}, useless {say(X['useless'])}; at birth {say(birth)})")
            for name, v in lines:
                print(f"      {name:42s} {say(v)}  {'yes' if span(v)[1] > 0 else 'no'}")
        print("  HE FOUND OUT BY HIMSELF WHAT A STONE IS FOR:", "YES" if all(yes.values()) else "no")
        a = LONG - 3 * EACH
        hunger = {room: np.array([100 * life(r, "hunger", a) / (LONG - a) for r in R[room]]) for room in ROOMS}
        v = hunger["useless"] - hunger["helps"]
        print(f"  it pays him (hunger, last 3,000 steps, useless minus helps): {'YES' if span(v)[1] > 0 else 'no'} {say(v)}   (helps {hunger['helps'].mean():.0f}, given {hunger['given'].mean():.0f}, useless {hunger['useless'].mean():.0f} of 100)")
        print("  only looked at, no word:")
        near = np.array([habit(r, "takes", LATE) - habit(r, "takes, none ripe", LATE) for r in R["helps"]])
        far = np.array([habit(r, "takes, none ripe", LATE) for r in R["helps"]])
        print(f"    takes, late, helps: with a hard fruit ripe {say([habit(r, 'takes', LATE) for r in R['helps']])}, with none ripe {say(far)}; the difference {say(near)}")
        print("    the same meals? hard fruits burst and pieces eaten in a life:", {room: (round(float(np.mean([life(r, "burst") for r in R[room]])), 1), round(float(np.mean([life(r, "pieces") for r in R[room]])), 1)) for room in ROOMS})
        for room in ROOMS:
            tot = lambda k, a=0, b=LONG: sum(life(r, k, a, b) for r in R[room])
            rate = lambda k, m, a, b: 100 * tot(k, a, b) / max(1, tot(m, a, b))
            e = lambda s, move, when: np.mean([share(x, s, move) for r in R[room] for t, x in r["exams"] if t in when])
            print(f"    {room:8s} in his life, first and last 3,000 steps: takes the stone ahead {rate('takes it', 'stone ahead', 0, 3000):.0f} -> {rate('takes it', 'stone ahead', a, LONG):.0f} of 100, fourth move with nothing ahead {rate('fourth', 'nothing ahead', 0, 3000):.0f} -> {rate('fourth', 'nothing ahead', a, LONG):.0f}; "
                  f"at a hard fruit pushes with a stone {rate('pushes with', 'at it with', 0, 3000):.0f} -> {rate('pushes with', 'at it with', a, LONG):.0f}, without {rate('pushes without', 'at it without', 0, 3000):.0f} -> {rate('pushes without', 'at it without', a, LONG):.0f}; carries {tot('carries', 0, 3000) / len(N) / 30:.0f} -> {tot('carries', a) / len(N) / 30:.0f} of 100 steps; "
                  f"opened {tot('opened', 0, 3000) / len(N) / 3:.1f} -> {tot('opened', a) / len(N) / 3:.1f} of 1,000 steps; starved {tot('starved', 0, 3000) / len(N) / 3:.1f} -> {tot('starved', a) / len(N) / 3:.1f} | exam late: A {e(0, 3, LATE):.0f} B {e(1, 3, LATE):.0f} C {e(2, 1, LATE):.0f} D {e(3, 1, LATE):.0f} E {e(4, 3, LATE):.0f}")
        if opened.std() > 0:
            print("    more lessons, more of the habit? order against order, helps:", {k: round(float(np.corrcoef(np.argsort(np.argsort(opened)), np.argsort(np.argsort([habit(r, k, LATE) for r in R["helps"]])))[0, 1]), 2) for k in ("takes", "uses")})
    for w in ("newborn", "random"):
        r = [read(w, "helps", i) for i in BOBS if file(w, "helps", i).exists()]
        if r:
            print(f"\n{w}: {len(r)}; opened {np.mean([life(x, 'opened') for x in r]) / LONG * 1000:.1f} of 1,000 steps, hunger {np.mean([life(x, 'hunger') for x in r]) / LONG * 100:.0f}, starved {np.mean([life(x, 'starved') for x in r]) / LONG * 1000:.1f}" + (f", late takes {np.mean([habit(x, 'takes', LATE) for x in r]):+.1f}, uses {np.mean([habit(x, 'uses', LATE) for x in r]):+.1f}" if r[0]["exams"] else ""))


if __name__ == "__main__":
    main()
