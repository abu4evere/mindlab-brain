"""The ear look (25 Dec 2026, night): a smell stays, a sound comes and goes. Can Bob keep in mind what he heard? (sound.py). The Bob with the fly's cells, 48 old Bobs (4000-4047), a look, no rule for pass or fail. My addition: the creator named hearing as the next sense, not these lives.
  python sound_look.py run [workers]
  python sound_look.py show

Room A and room B look alike and have no smell. The good food of A is bad in B. Only the tone tells where he is. One life here, one there, from birth, 10,000 steps, always learning, as in smell_look.py part 1.
always (the nose of smell_look.py, not run again)   1 in 5   1 in 20   at the door (once, when a life begins)
"Tells the rooms apart" as in smell_look.py: 0 for one who goes for the same food in both rooms, 100 for one who is always right. The exam rooms are the same in A and B; only the tone differs.
Also: how long ago did he hear the tone when he bit? Does he forget it on the way?

Guesses, written before the first exam of this look and before I know what came of the nose (25 Dec, 03:38), at the end:
  1 in 5: 30 (above 0: 85%). 1 in 20: 10 (above 0: 55%). At the door: 2 (above 0: 20%; he hears only some 40 door bells in his whole life). The rarer the tone, the worse (80%).
  Within "1 in 20" he is better when the tone was just now than when it was long ago (75%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import sound as N

S = N.S
OUT, SEEDS, ARMS, MARKS = S.HERE.parents[1] / "output" / "room_smell", range(4000, 4048), ("1 in 5", "1 in 20", "at the door"), (3_000, 6_000, 10_000)


def life(arm, seed):
    p = OUT / f"sound_{arm.replace(' ', '_')}_{seed}.json"
    if p.exists():
        return
    L, o, n = N.rooms(seed, arm), {"exams": {}, "lived": []}, 0
    for m in MARKS:
        x = L.go(m - n)
        n = m
        o["lived"].append([100 * x[:, 0].mean(), *x[:, 1:].sum(0)])
        for i in (0, 1):
            o["exams"][f"{m} {i}"] = [int(L.good), L.exam(lambda w: L.set(w, i)).tolist()]
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(a, s) for s in SEEDS for a in ARMS if not (OUT / f"sound_{a.replace(' ', '_')}_{s}.json").exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    show, iv = S.H.show, S.H.interval
    D = {a: [json.loads((OUT / f"sound_{a.replace(' ', '_')}_{s}.json").read_text()) for s in SEEDS] for a in ARMS}
    D["always (nose)"] = [json.loads((OUT / f"room_nose_{s}.json").read_text()) for s in SEEDS]
    D["nothing"] = [json.loads((OUT / f"room_nothing_{s}.json").read_text()) for s in SEEDS]
    who = ("always (nose)", *ARMS, "nothing")

    def read(a, m):
        """Bob, room, exam room: (1 right, 0 wrong, -1 no bite; steps or 0)."""
        out = []
        for d in D[a]:
            for i in (0, 1):
                good, x = d["exams"][f"{m} {i}"]
                x = np.array(x).reshape(40, -1)
                out.append(np.stack([np.where(x[:, 0] < 0, -1, x[:, 0] == abs(good - i)), x[:, 1] if x.shape[1] > 1 else np.zeros(40, int)], 1))
        return np.array(out).reshape(len(SEEDS), 2, 40, 2)
    bal = lambda x: 100 * ((x == 1).mean(-1) - (x == 0).mean(-1)).mean(1)
    print(f"Tells the rooms apart (0 = the same food in both, 100 = always right), 48 old Bobs\n{'':28s}" + "".join(f"{a:20s}" for a in who))
    for m in MARKS:
        print(f"{f'after {m:,} steps':28s}" + "".join(f"{show(iv(bal(read(a, m)[..., 0]))):20s}" for a in who))
    print(f"{'hunger in the last part':28s}" + "".join(f"{show(iv(np.array([d['lived'][-1][0] for d in D[a]]))):20s}" for a in who))
    print(f"{'deaths in the last part':28s}" + "".join(f"{show(iv(np.array([d['lived'][-1][1] for d in D[a]], float))):20s}" for a in who))
    print("\nAt the end: right minus wrong per 100 bites, by how many steps ago he heard the tone when he made the move to the bite (number of bites)")
    for a in ARMS:
        x = read(a, MARKS[-1]).reshape(-1, 2)
        x = x[x[:, 0] >= 0]
        ago = (x[:, 1] - 1) % N.EVERY[a]
        print(f"{a:14s}" + "   ".join(f"{lo}-{hi if hi < 999 else ''}: {100 * (2 * x[(ago >= lo) & (ago <= hi), 0].mean() - 1):+.0f} ({((ago >= lo) & (ago <= hi)).sum()})" for lo, hi in ((0, 0), (1, 2), (3, 4), (5, 9), (10, 19), (20, 999)) if ((ago >= lo) & (ago <= hi)).any()))


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
