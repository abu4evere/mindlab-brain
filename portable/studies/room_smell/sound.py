"""Two rooms, an ear (25 Dec 2026), the creator: "We also can do with other things like hearing and go on to test sensory cells." The rooms look alike and smell of nothing. Each has its own tone. A smell stays; a sound comes and goes, so between two tones he must keep in himself which one he heard.
To him the ear is two more numbers, like the nose in smell.py: how loud tone 1 and tone 2 are now. The same loudness (1.5). Nothing in the brain is changed.
always       the tone never stops (the same numbers as the nose: a check)
1 in 5       it sounds on every 5th step, 1 in 20 on every 20th
at the door  it sounds once, in the first moment of every life, and never again"""
import copy
import numpy as np
import smell as S

EVERY = {"always": 1, "1 in 5": 5, "1 in 20": 20, "at the door": 10 ** 9}


class SoundRooms(S.TwoHouses):
    n_senses = 34

    def __init__(self, every, **k):
        super().__init__(**k)
        self.every, self.tone = every, np.zeros(2)

    def _obs(self):
        o = super()._obs()
        return S.Obs(np.concatenate([o.senses, self.tone if self.t % self.every == 0 else np.zeros(2)]), o.needs, o.done)


class Life(S.Life):
    def exam(self, prepare):
        """As in smell.py, and also how many steps he took: (food, steps)."""
        if not hasattr(self, "c"):
            self.c = S.B.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b, day, out = self.c, self.test, self.day(), []
        for q, w in self.self_now().items():
            for n, a in c.parts(0)[q].items():
                a[...] = w[n]
        prepare(b)
        for k in range(S.R.ROOMS):
            for t in (False, True):
                for q, v in day[0].items():
                    setattr(c, q, copy.deepcopy(v))
                c.rng.bit_generator.state = copy.deepcopy(day[1])
                b.twin = t
                o = b.reset(S.R.room(self.seed, 3, k))
                while not o.done and b.ate < 0:
                    o = b.step(c.act(o))
                out.append((b.ate, b.t))
        return np.array(out)


def rooms(seed, arm):
    look, good = S.R.homes(seed)[0]

    def set_room(w, i):
        w.look, w.good, w.tone = look, abs(good - i), S.LOUD * np.eye(2)[abs(look - i)]
    L = Life(seed, arm, lambda: SoundRooms(EVERY[arm]), set_room)
    L.good = good
    return L
