"""The smell look (25 Dec 2026, night), the creator's experiment: everything the same, only the smell differs. Does Bob use his nose? (smell.py). The Bob with the fly's cells, 48 old Bobs (4000-4047). Not a test, no rule for pass or fail.
  python smell_look.py run [workers]     every life that is not done yet
  python smell_look.py show              the tables

PART 1, THE SMELL OF A ROOM (their experiment). Room A and room B, one life here, one there, from birth, 10,000 steps, always learning. What is good food in A is bad in B. How can he know where he is?
eyes         the walls look different, no smell (as in look 6)
nose         the walls look the same, only the smell differs. As loud as all his 8 wall rays together (1.5)
quiet nose   the same, a third as loud: as one ray (0.5)
both         walls and smell
nothing      no difference at all: he must fail (telling the rooms apart is then 0 by design)
random       random moves (only hunger and deaths)
Exams with learning off, up to the first bite, the same 20 rooms and their twins each time.
  tells the rooms apart = the mean of the two balances (good minus bad first bites per 100). 0 for one who goes for the same food in both rooms, 100 for one who is always right.
  THE PROOF, for "nose": the exam in A and the exam in B are the same rooms, number by number, only the smell is exchanged. So all he does differently he does because of the smell.
  WHO WINS, for "both" at the end: the walls of A with the smell of B, and the other way round. 100 = always the food his eyes say, -100 = always the food his nose says. And: the smell is gone, only the walls are left.
PART 2, THE SMELL OF A FOOD (added by me; the creator also said "to eat food"). One room, one rule, 6,000 steps. How can he know which food is which?
eyes tell       the foods look different, no smell (as always)
nose tells      both look alike, each kind smells different, stronger when nearer, left and right
both tell       look and smell; at the end the smells of the two foods are exchanged (who wins?) and taken away
wrong nose      both look alike, and he smells foods that are not there (0 by design)
nothing tells   both look alike, no smell (0 by design)
random          random moves

My guesses before the first exam (25 Dec, 03:28). I told the creator at about 03:00: smell alone works, a bit worse than eyes; with both he mostly trusts his eyes. In numbers, at the end:
  Part 1, tells the rooms apart: eyes 47, nose 42, quiet nose 20, both 52, nothing 0. Nose is above 0 (95%); nose is worse than eyes (55%); quiet nose is worse than nose (85%); both is better than eyes (65%). Who wins: eyes, +25 (60%).
  Part 2, balance: eyes tell 80, nose tells 35, both tell 80. Nose tells is above 0 (85%) and well below eyes tell (90%). Who wins: eyes (90%), and he hardly notices when the smell is gone."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import smell as S

OUT, SEEDS = S.HERE.parents[1] / "output" / "room_smell", range(4000, 4048)
MARKS = {"room": (1_000, 3_000, 6_000, 10_000), "food": (1_000, 3_000, 6_000)}
ARMS = {"room": S.ROOM_ARMS, "food": S.FOOD_ARMS}


def life(part, arm, seed):
    p = OUT / f"{part}_{arm.replace(' ', '_')}_{seed}.json"
    if p.exists():
        return
    L, o, n = (S.rooms if part == "room" else S.foods)(seed, arm), {"exams": {}, "lived": []}, 0
    ex = lambda name, **k: o["exams"].__setitem__(name, [int(L.good), L.exam(lambda w: L.set(w, **k)).tolist()])
    for m in MARKS[part]:
        x = L.go(m - n)
        n = m
        o["lived"].append([100 * x[:, 0].mean(), *x[:, 1:].sum(0)])
        if arm != "random":
            for i in ((0, 1) if part == "room" else (0,)):
                ex(f"{m} {i}", i=i)
    if arm == "both":
        for i in (0, 1):
            ex(f"against {i}", i=i, smell=1 - i), ex(f"no smell {i}", i=i, smell=-1)
    if arm == "both tell":
        ex("against 0", nose="swapped"), ex("no smell 0", nose="")
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(p, a, s) for p in ARMS for s in SEEDS for a in ARMS[p] if not (OUT / f"{p}_{a.replace(' ', '_')}_{s}.json").exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    show, iv = S.H.show, S.H.interval
    for part in ARMS:
        D = {a: [json.loads((OUT / f"{part}_{a.replace(' ', '_')}_{s}.json").read_text()) for s in SEEDS] for a in ARMS[part]}
        who, two = [a for a in ARMS[part] if a != "random"], (0, 1) if part == "room" else (0,)

        def right(a, name):                                                # Bob, room, first bite: 1 the good food of this room (by the walls in "against"), 0 the bad, -1 none
            out = []
            for d in D[a]:
                r = []
                for i in two:
                    good, bite = d["exams"][f"{name} {i}"]
                    bite = np.array(bite)
                    r.append(np.where(bite < 0, -1, bite == abs(good - i)))
                out.append(r)
            return np.array(out)
        bal = lambda x: 100 * ((x == 1).mean(-1) - (x == 0).mean(-1)).mean(1)
        print(f"\nPART {'1, the smell of a room: tells the rooms apart (0 = the same food in both, 100 = always right)' if part == 'room' else '2, the smell of a food: balance'}, 48 old Bobs\n{'':34s}" + "".join(f"{a:20s}" for a in ARMS[part]))
        for m in MARKS[part]:
            print(f"{f'after {m:,} steps':34s}" + "".join(f"{show(iv(bal(right(a, m)))):20s}" for a in who))
        last = MARKS[part][-1]
        base = bal(right(who[0], last))
        print(f"{'minus ' + who[0] + ', Bob by Bob, at the end':34s}{'':20s}" + "".join(f"{show(iv(bal(right(a, last)) - base)):20s}" for a in who[1:]))
        if part == "room":
            print(f"{'rooms right in both, %, at the end':34s}" + "".join(f"{show(iv(100 * (right(a, last) == 1).all(1).mean(-1))):20s}" for a in who))
            print(f"{'nose minus quiet nose':34s}{show(iv(bal(right('nose', last)) - bal(right('quiet nose', last))))}")
        print(f"{'no bite at all, %, at the end':34s}" + "".join(f"{100 * (right(a, last) == -1).mean():<20.1f}" for a in who))
        L = {a: np.array([d["lived"] for d in D[a]], float) for a in D}
        print(f"{'hunger in the last part':34s}" + "".join(f"{show(iv(L[a][:, -1, 0])):20s}" for a in L))
        print(f"{'deaths in the last part':34s}" + "".join(f"{show(iv(L[a][:, -1, 1])):20s}" for a in L))
        b = "both" if part == "room" else "both tell"
        print(f"who wins, {b}: {show(iv(bal(right(b, 'against'))))}  (100 = always his eyes, -100 = always his nose);  the smell is gone: {show(iv(bal(right(b, 'no smell'))))}, with it {show(iv(bal(right(b, last))))}")


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
