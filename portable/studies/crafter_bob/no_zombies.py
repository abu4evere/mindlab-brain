"""If zombies did no harm, how long would random moves live, and what would kill them then? The Bobs' game is not changed.   python no_zombies.py 40"""
import sys, time
import numpy as np
sys.path.insert(0, "D:/mindlab")
import crafter_body as B
from crafter import objects
harmless = "with" not in sys.argv
if harmless:
    was = objects.Zombie.update
    def update(self):
        h = self.player.health
        was(self)
        self.player.health = max(h, self.player.health)
    objects.Zombie.update = update
d, t, w, L, zero, food0 = np.random.default_rng(0), time.time(), B.CrafterBody(), [], 0, 0
for k in range(int(sys.argv[1])):
    o, n = w.reset((k % 400, k)), 0
    while not o.done:
        o, n = w.step(int(d.integers(17))), n + 1
    i = w.p.inventory
    L.append(n); zero += min(i["drink"], i["food"]) == 0
print(f"{len(L)} lives of random moves, zombies {'harmless' if harmless else 'as they are'}: mean {np.mean(L):.0f} steps, middle half {np.percentile(L, [25, 75])}; thirst or hunger at the very end in {100 * zero / len(L):.0f}%; {time.time() - t:.0f} s")
