"""The lives and exams of one Bob in one arm, for the test "the same food behind other walls" (design/portable_brain/study_same_thing_frozen.md).
Everyone grows up at home, then goes two roads from the same grown Bob: other walls with his rule (same), other walls with the other rule (turned). Learning goes on.

today     the Bob we have
fades     the weights of a sense that has never spoken in his life shrink by 1 in 1,000 each step
decay     the old known way: the weights of all senses shrink a bit each step, always
small     the other simple way: all weights from the senses start at 0.3 of their size
surgery   today's Bob; on the day he moves WE set the wires of the senses that never spoke to zero (help from outside: a mark, not a rival)
both      today's Bob, grew up behind both kinds of walls, a room of each in turn (a mark for what is possible)
newborn   born behind the other walls
random    random moves"""
import numpy as np
import walls_look as W

H, R = W.H, W.R
HOME, TURNED, SAME = 0, 1, 2  # houses: (his walls, his rule), (other walls, other rule), (other walls, his rule)
GROW, AGES = 3_000, (0, 300, 1_000)
FADE, DECAY, SMALL = 1e-3, 1e-4, 0.3
HUNGER, DIED, GOOD, BAD, STOOD = range(5)


class Life(W.Life):
    def __init__(self, seed, arm, small=SMALL):
        super().__init__(seed, "today")
        self.kind, self.n = arm, np.zeros(32)
        ad = self.ag._bundles[0].adapter
        self.wires = ad.params["inp.W"], ad.slow_inp["W"]
        self.keep = {"fades": 1 - FADE, "decay": 1 - DECAY}.get(arm)
        if arm == "small":
            for m in self.wires:
                m[:32] *= small
        self.chance = np.random.default_rng([seed, 98])

    def go(self, houses, what, steps):
        """Normal lives, room after room, in the houses of the list in turn; the last life is cut off. Returns what happened, step by step."""
        ag, w, rows, dice = self.ag, self.world, [], self.kind == "random"
        w.twin = False
        while len(rows) < steps:
            k = self.k[what] = self.k.get(what, -1) + 1
            w.look, w.good = self.houses[houses[k % len(houses)]]
            o = w.reset(R.room(self.seed, what, k))
            self.n += o.senses != 0
            while not o.done and len(rows) < steps:
                a, at = int(self.chance.integers(3)) if dice else ag.act(o), w.at
                x = w.step(a)
                self.n += x.senses != 0
                if not dice:
                    ag.learn(o, a, x)
                if self.keep:
                    s = self.n == 0 if self.kind == "fades" else slice(None)
                    for m in self.wires:
                        m[:32][s] *= self.keep
                rows.append((w.hunger, x.done and w.hunger >= 1 - 1e-9, w.ate == w.good, w.ate == 1 - w.good, w.at == at))
                o = x
        return np.array(rows, float)

    def surgery(self):
        for m in self.wires:
            m[:32][self.n == 0] = 0


def road(seed, arm, house, exams=True, **how):
    """What happened in the 1,000 steps in `house`, and the exams: at home when grown up, there at AGES, at home again."""
    L, ex = Life(seed, arm, **how), []
    if arm not in ("newborn", "random"):
        L.go((HOME, SAME) if arm == "both" else (HOME,), 0, GROW)
    if arm == "surgery":
        L.surgery()
    if exams:
        ex.append(L.test_in(HOME))
        ex.append(L.test_in(house))
    rows = []
    for i in (1, 2):
        rows.append(L.go((house,), 1, AGES[i] - AGES[i - 1]))
        if exams:
            ex.append(L.test_in(house))
    if exams:
        ex.append(L.test_in(HOME))
    return np.concatenate(rows), np.array(ex)
