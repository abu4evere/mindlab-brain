"""Knowing answer by answer what still holds (design/memory_outside_v13.md). Practice only, with the practice eyes 900 and the dice 920 to 923 of v10 and v11.
  python holds.py same                 the changed rivals.py lives the old lives (long, both)
  EYES= | self | blind python holds.py try 4 | show
  since    every answer of every stay is judged by all that was heard since the sign, and every answer gets the same share
  sinceown the same judging without the even shares"""
import json
import sys

import calm
import fresh
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

calm.HOW.update({"since": dict(MIND=True, EXTRA=300, NAMES=True, SINCE=True, EVEN=True), "sinceown": dict(MIND=True, EXTRA=300, NAMES=True, SINCE=True)})
MINE, SEEDS = ("since", "sinceown"), fresh.SEEDS


def one(job):
    R.SINCE = job[0] in MINE
    return fresh.one(job)


def same(way):
    R.SINCE = False
    old = json.loads((calm.HOME.parent / f"{calm.HOME.name}_{way}" / "turned" / "catch" / "920.json").read_text())
    calm.HOW["again_" + way] = calm.HOW[way]
    calm.one(("again_" + way, "turned", "catch", 920))
    new = json.loads(R.file("turned", "catch", 920).read_text())
    R.file("turned", "catch", 920).unlink()
    return way, "same life:", old == new


if __name__ == "__main__":
    if sys.argv[1] == "same":
        with ProcessPoolExecutor(2) as ex:
            for r in ex.map(same, ("long", "both")):
                print(*r, flush=True)
        sys.exit()
    if sys.argv[1] == "try":
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for job, sec in ex.map(one, [(y, w, s) for s in SEEDS for w in R.WORLDS for y in MINE]):
                print(*job, sec, "s", flush=True)
        print("HOLDS DONE", flush=True)
    for w in R.WORLDS:
        ways = [y for y in ("long", "even", "both") + MINE + ("amr", "keep") if all((calm.HOME.parent / f"{calm.HOME.name}_{'known' if y in fresh.TOLD else y}" / w / (y if y in fresh.TOLD else "catch") / f"{s}.json").exists() for s in SEEDS)]
        V = {y: np.array([fresh.look(y, w, s) for s in SEEDS]) for y in ways}
        print(f"\n{calm.HOME.name}, {w}, practice, {len(SEEDS)} lives\n{'':40s}" + "".join(f"{y:>9s}" for y in V))
        for i, name in enumerate(("whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay")):
            print(f"{name:40s}" + "".join(f"{V[y][:, i].mean():9.1f}" for y in V))
        for y in [m for m in MINE if m in V]:
            print(f"  {y} minus long, life by life: whole", np.round(V[y][:, 0] - V["long"][:, 0], 1).tolist(), "back", np.round(V[y][:, 1] - V["long"][:, 1], 1).tolist(), "new", np.round(V[y][:, 3] - V["long"][:, 3], 1).tolist())
        if "since" in V:                                                    # how good the judging is, step by step after a change into a new world and back into a known one
            R.OUT = calm.HOME.parent / f"{calm.HOME.name}_since"
            for kind in ("new", "known"):
                rows = {}
                for s in SEEDS:
                    j = json.loads(R.file(w, "catch", s).read_text())
                    e, plan, H = [0] + j["ends"], R.PLAN[w], {h[0]: h[1:] for h in j["how"]}
                    for p in range(1, len(plan)):
                        if (plan[p] in plan[:p]) == (kind == "known"):
                            for d in (10, 20, 30, 50, 100, 200, 500):
                                if e[p] + d in H:
                                    rows.setdefault(d, []).append(H[e[p] + d])
                print(f"  {kind} world, steps after the change: relived that truly holds (of 100), of what holds may be relived (of 100), answers at hand (of 10): " + "  ".join(f"{d}: {100 * np.mean([r[0] for r in v]):.0f} {100 * np.mean([r[1] for r in v]):.0f} {np.mean([r[2] for r in v]):.1f}" for d, v in rows.items()))
