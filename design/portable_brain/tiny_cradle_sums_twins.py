"""Paper sum after council round 2, no Bob: does "knows nothing" really give 50% in the exam rooms? python tiny_cradle_sums_twins.py"""
import numpy as np
from tiny_cradle_sums import House, player
class Swap(House):
    """The same room with the two foods exchanged."""
    def put(s, k): super().put(k ^ s.swap)
def first(kind, look, room, swap, slip, seed):
    w = Swap(look); w.swap = swap; w.reset(room); g = np.random.default_rng([room, seed]); end = False
    while not end:
        _, end = w.step(player("random" if g.random() < slip else kind, w, g))
        if w.right + w.wrong: return float(w.right > 0)
    return np.nan
for name, plan in (("40 rooms by dice", [(20000 + i, 0) for i in range(40)]), ("20 rooms, each twice with the foods exchanged", [(20000 + i, s) for i in range(20) for s in (0, 1)])):
    for kind, slip in (("any", 0), ("any", .2), ("random", 0), ("knows", .2)):
        a, b = [np.nanmean([first(kind, look, r, s, slip, 1) for r, s in plan]) for look in (0, 1)]
        print(f"{name}: {kind}, slips {slip}: food X good {100*a:.0f}%, food Y good {100*b:.0f}%")
