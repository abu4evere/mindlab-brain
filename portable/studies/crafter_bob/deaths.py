"""How does one die in Crafter? Random moves, the same worlds: what took the last health, and what was it like before.   python deaths.py 120"""
import sys, time
import numpy as np
sys.path.insert(0, __file__.replace("\\", "/").split("/portable/")[0] if "/portable/" in __file__.replace("\\", "/") else "D:/mindlab")
import crafter_body as B
from crafter import objects
d, t = np.random.default_rng(0), time.time()
why, lens, asleep, drop = {}, [], 0, []
hit = {}
def damage_watch():
    for cls, name in ((objects.Zombie, "zombie"), (objects.Arrow, "arrow")):
        was = cls.update
        def update(self, was=was, name=name):
            p = hit.get("p"); h = p._health if hasattr(p, "_health") else p.inventory["health"]
            was(self)
            if p.inventory["health"] < h: hit["by"] = (name, h - p.inventory["health"], p.sleeping or hit.get("slept", False))
        cls.update = update
damage_watch()
w = B.CrafterBody()
for k in range(int(sys.argv[1])):
    o, n = w.reset((k % 400, k)), 0
    hit.clear(); hit["p"] = w.p; H = [9]
    while not o.done:
        hit["slept"] = w.p.sleeping; hit.pop("by", None)
        o, n = w.step(int(d.integers(17))), n + 1
        H.append(w.p.inventory["health"])
    pos = w.env._world[w.p.pos][0]
    cause = "lava" if pos == "lava" else hit["by"][0] + (", asleep" if hit["by"][2] else ", awake") if "by" in hit else "thirst or hunger" if min(w.p.inventory["drink"], w.p.inventory["food"]) == 0 else "?"
    why[cause] = why.get(cause, 0) + 1
    lens.append(n); drop.append(H[-2])
print(f"{len(lens)} lives, {time.time() - t:.0f} s; length: mean {np.mean(lens):.0f}, middle half {np.percentile(lens, [25, 75])}; health one step before the end {np.mean(drop):.1f}")
print({k: f"{100 * v / len(lens):.0f}%" for k, v in sorted(why.items(), key=lambda q: -q[1])})
