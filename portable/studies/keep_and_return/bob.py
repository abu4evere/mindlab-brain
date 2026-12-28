"""The Bob of the study "keep and return" (papers/forgetting_research_plan_v3_2026-12-28.md). Bob himself (portable/core, portable/fast) is not changed: this is today's Bob (inner states
refreshed, own predictor and scorer per body, a curiosity that wakes up) with a memory that keeps his whole life and one of two rules for the older half of what he relives:
  E  evenly      S  by surprise (an adaptation of prioritized replay; core.cpp says how)
The rule can be changed at any moment (`rule`); both rules keep the same notes. `twin` makes a whole copy. python bob.py builds the engine."""
import copy
import ctypes as C
import dataclasses
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.config import Config  # noqa: E402
from portable.fast import build, engine  # noqa: E402

LIB = HERE.parents[1] / "output" / "keep_and_return_engine" / build.LIB.name
engine.LIB, engine._lib = LIB, None
ALPHA, BETA, EPS = 0.6, 0.4, 1e-5  # the published starting values for picking in proportion (eps: small against his usual error, about 0.001); the study's own are fixed on old Bobs before the lock
STATE = ("h", "h_slow", "prev_action", "prev_needs", "z", "region")  # his short-term state
RULES = {"E": 4, "S": 5, "X": 6, "K": 4, "L": 4, "M": 4}  # X, a control: as S, but every moment picked by surprise is exchanged for one picked evenly
# K, L and M pick evenly, as E; only the share differs: K relives share[0] from his whole life, L share[1], M half


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    return build.build(LIB)


def lib():
    if not LIB.exists() or LIB.stat().st_mtime < (HERE / "core.cpp").stat().st_mtime:
        raise RuntimeError("build the engine of this study first: python bob.py")
    L = engine.lib()
    if not hasattr(L, "study"):
        V, D, I = C.c_void_p, C.c_double, C.c_int
        for name, res, args in (("pb_life", I, [V, D, D, D]), ("pb_dial", None, [V, D]), ("pb_gap", I, [V, C.c_int64, C.c_int64]), ("pb_skip", None, [V, I]), ("pb_swap", I, [V, V, C.c_int64, C.c_int64]), ("pb_moment", I, [V, C.c_int64, V, V, V]), ("pb_from", None, [V, C.c_int64]), ("pb_copy", I, [V, V, I]), ("pb_notes", C.c_int64, [V, V, V]), ("pb_weights", I, [V, V]),
                                ("pb_store", I, [V, V, V]), ("pb_picked", I, [V, V])):
            f = getattr(L, name)
            f.restype, f.argtypes = res, args
        L.study = True
    return L


class Bob(engine.FastAgent):
    def __init__(self, seed, rule="E", alpha=ALPHA, beta=BETA, eps=EPS, share=(.5, .5), dial=False, **settings):
        """`share`: which part of what he relives comes from his whole life, under E and under S; the rest from his last 500 moments.
        `dial`: the scorer follows this share too (else its moments come evenly from the whole life, as in today's Bob)."""
        self.dial = dial
        self.made, self.share = (seed, rule, alpha, beta, eps, share, dial, settings), {"E": share[0], "S": share[1], "X": share[1], "K": share[0], "L": share[1], "M": .5}
        self.arrays, self.curious = [], True  # every array the engine works on, in the order it got them; curious: with learning off, does his curiosity stay as it was
        with self._written():
            super().__init__(dataclasses.replace(Config(), relive="even", **settings), np.random.default_rng(seed))
        assert self.cfg.refresh and self.cfg.own_knowhow and lib().pb_life(self._c, alpha, beta, eps) == 0
        self.rule = rule

    def _written(self):
        """While open, every table of arrays that goes to the engine is also noted in `self.arrays`."""
        bob, real = self, engine._table

        class Open:
            def __enter__(self):
                engine._table = lambda arrays: (bob.arrays.extend(arrays), real(arrays))[1]

            def __exit__(self, *_):
                engine._table = real
        lib()
        return Open()

    @property
    def rule(self):
        return self._rule

    @rule.setter
    def rule(self, r):
        self._rule = r
        self._L.pb_ways(self._c, RULES[r], 1)
        self.cfg = dataclasses.replace(self.cfg, replay_old_share=self.share[r])
        if self.dial:
            self._L.pb_dial(self._c, self.share[r])

    def attach(self, body):
        with self._written():
            return super().attach(body)

    def act(self, obs):
        if self.learning or not self.curious:
            return super().act(obs)
        # learning off, curiosity as it was: the situation he takes this for, without moving what he knows of situations; the pull of each action as it stands
        lp, seen = self._bundles[self._attached_id].lp, {}

        def pull(a):
            if "r" not in seen:
                d = [np.inf if p is None else float(np.dot(self._hsn - p, self._hsn - p)) for p in lp._protos]
                seen["r"] = int(np.argmin(d)) if min(d) < np.inf else None
            return 0.0 if seen["r"] is None else lp.bonus(seen["r"], a)
        plain = self.plan_fn
        self.plan_fn = lambda z, n, emb, m, v, needs, _, cfg, rng: plain(z, n, emb, m, v, needs, pull, cfg, rng)
        try:
            return super().act(obs)
        finally:
            self.plan_fn = plain

    def state(self):
        return {k: copy.deepcopy(getattr(self, k)) for k in STATE}

    def put(self, state, dice=None):
        for k, v in state.items():
            setattr(self, k, copy.deepcopy(v))
        if dice is not None:
            self.rng.bit_generator.state = copy.deepcopy(dice)

    def dice(self):
        return copy.deepcopy(self.rng.bit_generator.state)

    def newborn(self):
        """Another one made just as he was."""
        seed, _, *numbers, settings = self.made
        return Bob(seed, self.rule, *numbers, **settings)

    def twin(self, memory=True):
        """A second Bob, the same in everything: weights, the state of the learning method, memory, notes of surprise, curiosity, short-term state, dice. Without `memory` only for an exam."""
        if self._pending is not None and self.learning:
            raise RuntimeError("a twin is made between two steps")
        t = self.newborn()
        for i in range(self._next_body_id):
            t.attach(self._body_refs[i])
        assert len(t.arrays) == len(self.arrays)
        for a, b in zip(t.arrays, self.arrays):
            a[...] = b
        t._attached_id = self._attached_id
        for i, b in self._bundles.items():
            lp = t._bundles[i].lp = copy.deepcopy(b.lp, {id(b.lp.rng): t.rng, id(b.lp.cfg): t.cfg})
            assert lp.rng is t.rng
        for k in ("last_z_after", "last_err_m", "last_lp_sig"):
            setattr(t, k, copy.deepcopy(getattr(self, k)))
        t.put(self.state(), self.dice())
        t.learning, t.curious, t.has_memory = self.learning, self.curious, memory
        bad = self._L.pb_copy(t._c, self._c, int(memory))
        assert bad == 0, bad
        return t

    def learn(self, *a):
        assert getattr(self, "has_memory", True), "this copy is only for an exam"
        super().learn(*a)

    def forget_before(self, moment):
        """He has only the moments from number `moment` on."""
        self._L.pb_from(self._c, moment)

    def forget_between(self, a, b, skip=False):
        """He does not have the moments from number `a` to `b` (without `b`). Only for one who relives his whole life evenly (rule K, share 1, dial).
        `skip`: he draws as if he still had them, and a lost one is passed over: the others are relived exactly as often as with all memories."""
        assert self._L.pb_gap(self._c, a, b) == 0
        self._L.pb_skip(self._c, int(skip))

    def swap_moments(self, other, a, b):
        """He and another copy of the same Bob exchange their moments from number `a` to `b` (without `b`). Weights and all else stay with each. A probe: nothing like this happens in a Bob's life."""
        bad = self._L.pb_swap(self._c, other._c, a, b)
        assert bad == 0, bad

    def moment(self, i):
        """Read-only: feelings before and after moment `i`, what he did, and whether that life ended there."""
        x, y, a = np.zeros(16), np.zeros(16), np.zeros(2, np.int32)
        n = self._L.pb_moment(self._c, i, engine._p(x), engine._p(y), a.ctypes.data)
        assert n
        return x[:n].tolist(), y[:n].tolist(), int(a[0]), bool(a[1])

    def notes(self):
        """Read-only: of every moment he ever learned from: how often his predictor relived it, with what summed weight, and its surprise."""
        n = self._L.pb_notes(self._c, None, None)
        p, w = np.zeros(n), np.zeros(n)
        self._L.pb_notes(self._c, engine._p(p), engine._p(w))
        return self.memory()[0], w, p

    def fingerprint(self):
        """One number for all he is: weights, the state of the learning method, short-term state, dice."""
        h = hashlib.sha256()
        for a in self.arrays:
            h.update(np.ascontiguousarray(a).tobytes())
        for k in STATE:
            v = getattr(self, k)
            h.update(repr(v).encode() if v is None or np.isscalar(v) else np.ascontiguousarray(v).tobytes())
        h.update(repr(self.rng.bit_generator.state).encode())
        return h.hexdigest()


class Here(Bob):
    """Our main Bob, not changed in anything: only in this engine, with its switches off, so that he too can be copied (for the exams)."""
    rule = "here"

    def __init__(self, seed):
        self.made, self.arrays, self.curious = (seed,), [], True
        with self._written():
            engine.FastAgent.__init__(self, Config(), np.random.default_rng(seed))

    def newborn(self):
        return Here(*self.made)


if __name__ == "__main__":
    print("built", make())
