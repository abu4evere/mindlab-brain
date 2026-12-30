"""What does the copy that leaves the fruit when he is full do instead? Only watched, nothing changed (design/portable_brain/own_eyes_v1.md, last part).
The same whole lives as whole_life.py, 12 of one kind on the check lands; every step of every body is written down by how hungry he was before it.
  python leisure.py run workers | show"""
import json
import sys
import time

import numpy as np

import whole_life as L
from concurrent.futures import ProcessPoolExecutor, as_completed

OUT, WHO = L.O.OUT / "leisure", ("own", "plain", "copy")
STATES = ("full", "a little hungry", "hungry")
THINGS = ("steps", "went a cell on", "onto a cell he never stood on", "turned on the way", "ate good", "ate bad", "took into the pouch", "buried", "dug", "ripe good fruit ahead", "bumped", "another body within 3 cells")


class Watched(L.Counted):
    table, been = np.zeros((3, len(THINGS))), {}

    def step(self, moves):
        was = [(b, b.at, b.heading, int(b.hunger >= .05) + int(b.hunger >= .3), 1 in L.beside(self, b)) for b in self.bodies]
        near = {b.k: any(o is not b and abs(o.at[0] - b.at[0]) + abs(o.at[1] - b.at[1]) <= 3 for o in self.bodies) for b in self.bodies}
        out = super().step(moves)
        for (b, at, head, i, fruit), a in zip(was, moves):
            seen = Watched.been.setdefault(b.k, {at})
            moved = b.at != at
            Watched.table[i] += (1, moved, b.at not in seen, moved and b.heading != head, b.ate == 1, b.ate == 0, b.did == "take", b.did == "bury", b.did == "dig", fruit, b.stopped, near[b.k])
            seen.add(b.at)
        return out


def job(who, s):
    Watched.table, Watched.been = np.zeros((3, len(THINGS))), {}
    L.T.long.QuickGround = Watched
    r = L.life(who, "alike", s, 9_200_000 + 10_000 * s)
    p = OUT / who / f"{s}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dict(table=Watched.table.tolist(), lives=[[x["name"], x["lived"], x["children"]] for x in r["lives"]], seconds=r["seconds"])))
    return who, s, r["seconds"]


def show():
    for i, state in enumerate(STATES):
        print(f"{state}: in 100 steps" + "".join(f"\n   {t:32s}" + "".join(f"{who} {np.mean(v):6.2f} {np.round(v, 1).tolist()}   " for who in WHO for v in [[100 * r["table"][i][k] / r["table"][i][0] for r in (json.loads(p.read_text()) for p in sorted((OUT / who).glob("*.json")))]]) for k, t in enumerate(THINGS) if k))
    print("share of the time", {who: (100 * t[:, 0] / t[:, 0].sum()).round().tolist() for who in WHO for t in [np.sum([json.loads(p.read_text())["table"] for p in (OUT / who).glob("*.json")], 0)]})


if __name__ == "__main__":
    if sys.argv[1] == "run":
        jobs = [(w, s) for s in L.LANDS for w in WHO]
        with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                print(time.strftime("%H:%M:%S"), *q.result(), f"{n} of {len(jobs)}", flush=True)
        print("LEISURE DONE", flush=True)
    show()
