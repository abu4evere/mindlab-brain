"""The Bobs of this study: the main Bob (Config()) with switches. The engine is this folder's (build_core.py). Bob himself (portable/core) is not changed.
  Bob(seed)                        the main Bob, move for move
  front="in"                       his senses are taken apart on the way in; he still guesses and stores the plain ones
  front="quiet"                    the plain way in stays; beside it wires from the taken-apart senses, which start at 0
  front="beside"                   like quiet, but these wires start by chance, like all his others; "beside, same": and both ways in start at .71, so that the whole is as loud as before
  front="own lines"                like beside, but each way in has lines of its own into the senses part: the plain senses the first half of d_in, the taken-apart ones the second half
  size=(d_in, d_z)                 how many lines into the senses part, how many numbers in it (main Bob 16, 24)
  relived=n                        how many stored moments his know-how relives at every step (main Bob 16)
  memory=n, old=x                  how many moments he can keep (main Bob 5,000); which part of what he relives is from his whole memory, not from the last 500 steps (main Bob .5)
  parts="white"/"used"             how they are taken apart: White (each against its own usual, and those that move together apart), Used (only against its own usual)
  parts="white, then still"        White, but it stops changing after 2,000 steps (to find reasons)
  dream=n, run=k                   his senses part relives too: n stretches of up to k steps every 16 steps
  weight=w                         how much what the senses part relives counts against the new steps
  calm=t                           his senses part learns ever more slowly: step / (1 + steps lived / t)
  step=x                           the step with which his senses part learns, times x
  every=k                          besides, his senses part relives every k steps (the stretches named by dream and run)
  parts="soft"/"half"              White, but as loud all together as his plain senses are; half: only half as far; "used soft": Used, as loud as before; "middle": only the middle is taken away; "soft, own middle": soft, but the middle stays; "even k": as soft, but a direction counts as at least k x the mean loudness, so what is very quiet stays quiet
  steady=t, whole=True/False       he acts with a slow copy of what he knows: the average of his know-how (predictor, need head, scorer) over about his last t steps (as long as he is younger, over all he has lived). Learning goes on in the quick one as before. whole: his senses part too, then his old slow copy (which his curiosity uses to know a situation again) is the one with t
  two=True                         with steady: he asks both, the quick one and the slow copy, and goes by the middle of what they expect of each move
The taking apart is learned from what comes in, for all senses alike; it sees no hunger and no food."""
import ctypes as C
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.config import Config  # noqa: E402
from portable.fast import engine  # noqa: E402
from portable.studies.quiet_wires import build_core  # noqa: E402

engine.LIB, engine._lib = build_core.LIB, None
FRONTS = {"plain": 0, "in": 1, "quiet": 2, "beside": 2, "beside, same": 2, "own lines": 2}


class Apart:
    """m and T, changed in place (the engine reads them): what he feels is T (s - m)."""
    def __init__(self, n, how, floor=1e-3):
        self.n, self.how, self.floor, self.m, self.C, self.T = 10, how, floor, np.zeros(n), np.eye(n), np.eye(n)
        self.felt = np.zeros(n)                                             # what the engine takes away

    def feel(self, x):
        if self.how == "white, then still" and self.n > 2_000:
            return
        self.n += 1
        d = x - self.m
        self.m += d / self.n
        self.felt[...] = 0 if self.how == "soft, own middle" else self.m
        self.C += (np.outer(d, x - self.m) - self.C) / self.n
        if self.n % 50 == 0:
            if self.how == "middle":
                pass
            elif self.how in ("used", "used soft"):
                v = np.diag(self.C)
                g = 1 / np.sqrt(v + self.floor)
                self.T[...] = np.diag(g * (np.sqrt(v.sum() / (g ** 2 * v).sum()) if self.how == "used soft" else 1))
            else:
                e, V = np.linalg.eigh(self.C)
                e = np.maximum(e, 0)
                g = (e + (float(self.how[5:]) * e.mean() if self.how.startswith("even") else self.floor)) ** (-.25 if self.how == "half" else -.5)
                if self.how in ("soft", "half", "soft, own middle") or self.how.startswith("even"):                            # the volume stays what it was
                    g = g * np.sqrt(e.sum() / (g ** 2 * e).sum())
                self.T[...] = V @ np.diag(g) @ V.T


def lib():
    L = engine.lib()
    if not hasattr(L, "quiet"):
        V, i = C.c_void_p, C.c_int
        L.pb_front.restype, L.pb_front.argtypes = None, [V, i, i, V, V, V, V]
        L.pb_dream.restype, L.pb_dream.argtypes = None, [V, i, i, i]
        L.pb_grown.restype, L.pb_grown.argtypes = None, [V, C.c_double, C.c_double, C.c_double, i]
        L.pb_dreamt.restype, L.pb_dreamt.argtypes = i, [V]
        L.quiet = True
    return L


class Bob(engine.FastAgent):
    def __init__(self, seed, front="plain", parts="white", dream=0, run=1, weight=1.0, calm=0.0, step=1.0, every=0, floor=1e-3, size=None, relived=None, memory=None, old=None, cfg=None, steady=0, whole=False, two=False):
        cfg = cfg or (replace(Config(), d_in=size[0], d_z=size[1]) if size else Config())
        cfg = replace(cfg, replay_batch=relived or cfg.replay_batch, replay_size=memory or cfg.replay_size, replay_old_share=old or cfg.replay_old_share)
        if whole:
            cfg = replace(cfg, slow_rate=0.0)                               # the slow copy is moved here, see learn
        super().__init__(cfg, np.random.default_rng(seed))
        self.know, self.mean = {}, {}
        self.two, self.steady, self.whole, self.quick, self.slow, self.age = two, steady, whole, {}, {}, {}
        if steady:
            self.plan_fn = self.calm_plan
            if whole:
                e = self.encoder
                self.quick["core"], self.slow["core"], self.age["core"] = [e.gru.params[k] for k in e.slow["gru"]], [e.slow["gru"][k] for k in e.slow["gru"]], 0
        self.front, self.kind, self.parts, self.floor, self.ways, self.seed = FRONTS[front], front, parts, floor, {}, seed
        if dream:
            lib().pb_dream(self._c, dream, run, seed)
        lib().pb_grown(self._c, weight, calm, step, every)

    def attach(self, body):
        i = super().attach(body)
        if self.front and i not in self.ways:
            n, k = body.n_senses, self.cfg.d_in
            a = Apart(n, self.parts, self.floor)
            a.wires, a.slow = [np.zeros((n, k)) for _ in range(3)], np.zeros((n, k))   # the wires, and what the optimiser remembers of them
            if self.kind.startswith("beside"):                              # chance wires, from dice of their own, as his other wires into the senses part are made
                f = .5 ** .5 if "same" in self.kind else 1.0
                b = self._bundles[i].adapter
                a.wires[0][...] = a.slow[...] = f * b.inp.params["W"].std() * np.random.default_rng([self.seed, 61, i]).standard_normal((n, k))
                b.inp.params["W"][:n] *= f
                b.slow_inp["W"][:n] *= f
            if self.kind == "own lines":
                b = self._bundles[i].adapter
                a.wires[0][:, k // 2:] = a.slow[:, k // 2:] = b.inp.params["W"].std() * np.random.default_rng([self.seed, 61, i]).standard_normal((n, k - k // 2))
                b.inp.params["W"][:n, k // 2:] = 0
                b.slow_inp["W"][:n, k // 2:] = 0
            lib().pb_front(self._c, self._cbody[i], self.front, engine._p(a.felt), engine._p(a.T), engine._table(a.wires), engine._p(a.slow))
            self.ways[i] = a
        if self.steady and i not in self.know:
            b = self._bundles[i]
            own = [m.params[n] for o in (b.model.opt, b.head.opt, b.value.opt) for m in o.modules for n in m.params] + ([b.adapter.act_emb] if self.whole else [])
            self.know[i], self.mean[i] = own, [x.copy() for x in own]
            self.quick[i], self.slow[i], self.age[i] = list(own), list(self.mean[i]), 0
            if self.whole:
                self.quick[i] += [b.adapter.inp.params[k] for k in b.adapter.slow_inp]
                self.slow[i] += [b.adapter.slow_inp[k] for k in b.adapter.slow_inp]
        return i

    def calm_plan(self, z, n_actions, act_emb, model, value, needs, lp_bonus, cfg, rng):
        bonus = [lp_bonus(a) for a in range(n_actions)]
        best = self.scores(z, needs, bonus) if self.two else 0
        now, mean = self.know[self._attached_id], self.mean[self._attached_id]
        own = [x.copy() for x in now]
        for x, m in zip(now, mean):
            x[...] = m
        try:
            slow = self.scores(self._hsn.copy() if self.whole else z, needs, bonus)
        finally:
            for x, m in zip(now, own):
                x[...] = m
        best = .5 * (best + slow) if self.two else slow
        ties = np.flatnonzero(best == best.max())                           # as fast_plan does
        return int(ties[0] if len(ties) == 1 else ties[int(rng.integers(len(ties)))]), self.calls

    def learn(self, obs_before, a, obs_after):
        super().learn(obs_before, a, obs_after)
        for i in self.quick:
            self.age[i] += 1
            f = max(1 / self.steady, 1 / self.age[i])
            for m, x in zip(self.slow[i], self.quick[i]):
                m += f * (x - m)

    def act(self, obs):
        assert self.h.shape == self.h_slow.shape == (self.cfg.d_z,), 'a head of another size'
        if self.front and self.learning:
            self.ways[self._attached_id].feel(np.asarray(obs.senses, float))
        return super().act(obs)
