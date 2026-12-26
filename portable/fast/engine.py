"""`FastAgent`: `portable.agent.Agent` with its arithmetic done by core.cpp. The brain is the same: same start, same random draws in
the same order, same rules; learning progress, situations and the worlds are the Python ones, untouched. Only rounding differs.

The weights stay in the Python agent's own arrays (changed in place), so whatever reads an `Agent` can read this one. Not kept up to
date here: gradients, `encoder.last_loss`, `replay`, and the optimisers' step counts (they live in C++).

`plan_fn` has the signature of `portable.core.imagine.plan`; a recorder may wrap it."""
import ctypes as C
from pathlib import Path

import numpy as np

from portable.agent import Agent
from portable.body import felt
from portable.core.replay import WAYS
from portable.fast import build
from portable.fast.build import LIB

D, I64 = C.c_double, C.c_int64
_lib = None


def lib():
    global _lib
    if _lib is None:
        if not LIB.exists() or LIB == build.LIB and LIB.stat().st_mtime < (Path(__file__).parent / "core.cpp").stat().st_mtime:  # a study checks its own engine
            raise RuntimeError("build the C++ engine first: python portable/fast/build.py")
        L, V, i = C.CDLL(str(LIB)), C.c_void_p, C.c_int
        for name, res, args in (("pb_new", V, [V] * 6), ("pb_free", None, [V]), ("pb_body", i, [V, i, i, i] + [V] * 5), ("pb_clear_window", None, [V]),
                                ("pb_act", D, [V, i, i, i] + [V] * 6), ("pb_plan", i, [V, i] + [V] * 4), ("pb_learn1", None, [V, i, i] + [V] * 5),
                                ("pb_learn2", None, [V, i, i, i, D, D] + [V] * 7), ("pb_learn3", None, [V, i] + [V] * 4), ("pb_memory", I64, [V] * 4)):
            f = getattr(L, name)
            f.restype, f.argtypes = res, args
        for name, args in (("pb_ways", [V, i, i]), ("pb_own", [V, i, V, V])):  # the engines of older studies do not have them
            if hasattr(L, name):
                f = getattr(L, name)
                f.restype, f.argtypes = None, args
        _lib = L
    return _lib


def _p(a):
    return a.ctypes.data


def _table(arrays):
    for a in arrays:
        assert a.dtype == np.float64 and a.flags.c_contiguous and a.flags.writeable
    return (C.c_void_p * len(arrays))(*[_p(a) for a in arrays])


def _with_opt(opt):
    """An optimiser's weights, then their running means, then their running variances."""
    module, = opt.modules
    keys = list(module.params)
    return _table([module.params[k] for k in keys] + [opt._m[0, k] for k in keys] + [opt._v[0, k] for k in keys]), keys


class FastAgent(Agent):
    def __init__(self, cfg, rng):
        super().__init__(cfg, rng)
        if cfg.lp_protos < 1 or cfg.top_k < 1 or cfg.depth < 1 or cfg.budget < 1:
            raise ValueError("bad planner settings")
        self._L, self._cbody = lib(), {}
        ints = (C.c_int * 9)(cfg.d_in, cfg.d_z, cfg.d_a, cfg.hidden, cfg.bptt, cfg.replay_size, cfg.depth, cfg.top_k, cfg.budget)
        reals = (D * 5)(cfg.lr, cfg.slow_rate, cfg.replay_old_share, cfg.reward_scale, cfg.gamma)
        gru, keys = _with_opt(self.encoder._core_opt())
        assert keys == ["W_z", "U_z", "b_z", "W_r", "U_r", "b_r", "W_n", "U_n", "b_n"]
        slow = _table([self.encoder.slow["gru"][k] for k in keys])
        model, keys = _with_opt(self.model.opt)
        assert keys == [f"{s}.{x}" for s in ("lin_z", "lin_a", "lin_o", "lin_s") for x in "Wb"]
        value, keys = _with_opt(self.value.opt)
        assert keys == ["0.W", "0.b", "1.W", "1.b"]
        self._c = C.c_void_p(self._L.pb_new(ints, reals, gru, slow, model, value))
        if cfg.relive != "surprise" or cfg.refresh:
            self._L.pb_ways(self._c, WAYS.index(cfg.relive), int(cfg.refresh))
        self._hn, self._hsn, self._za = (np.zeros(cfg.d_z) for _ in range(3))
        self._errs, self._sizes = np.zeros(3), np.zeros(2, np.int64)
        self.plan_fn = self.fast_plan

    def __del__(self):
        if getattr(self, "_c", None):
            self._L.pb_free(self._c)
            self._c = None

    def attach(self, body):
        before = self._attached_id
        i = super().attach(body)
        if i not in self._cbody:
            b = self._bundles[i]
            if b.n_actions >= self.cfg.budget or body.n_needs > 16 or body.n_senses + body.n_needs > 512:
                raise NotImplementedError("this body is too large for the C++ engine")
            ad, k1 = _with_opt(self.encoder._adapter_opt(b.adapter))
            hd, k2 = _with_opt(b.head.opt)
            ha, k3 = _with_opt(b.heads._opt_action)
            hb, k4 = _with_opt(b.heads._opt_blind)
            assert k1 == ["inp.W", "inp.b", "act_emb", "dec.0.W", "dec.0.b", "dec.1.W", "dec.1.b"] and k2 == ["lin_on.W", "lin_on.b", "lin_sn.W", "lin_sn.b"]
            assert k3 == [f"{s}.{x}" for s in ("lin_z", "lin_a", "lin_o", "lin_s") for x in "Wb"] and k4 == ["0.W", "0.b", "1.W", "1.b"]
            self._cbody[i] = self._L.pb_body(self._c, body.n_senses, body.n_needs, b.n_actions, ad, _table([b.adapter.slow_inp["W"], b.adapter.slow_inp["b"]]), hd, ha, hb)
            if b.model is not self.model:
                self._L.pb_own(self._c, self._cbody[i], _with_opt(b.model.opt)[0], _with_opt(b.value.opt)[0])
        if before is not None and before != i:
            self._L.pb_clear_window(self._c)
        return i

    def scores(self, z, needs, bonus):
        """The best imagined score of each first action (what `plan` compares), given each action's pull."""
        best, bonus = np.empty(len(bonus)), np.asarray(bonus, np.float64)
        self.calls = self._L.pb_plan(self._c, self._cbody[self._attached_id], _p(z), _p(needs), _p(bonus), _p(best))
        return best

    def memory(self):
        """Read-only: for every moment he ever learned from, in order: how often his action model and his scorer relived it, and
        whether he still has it."""
        n = self._L.pb_memory(self._c, None, None, None)
        m, v, kept = np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.uint8)
        self._L.pb_memory(self._c, _p(m), _p(v), _p(kept))
        return m, v, kept.astype(bool)

    def fast_plan(self, z, n_actions, act_emb, model, value, needs, lp_bonus, cfg, rng):
        best = self.scores(z, needs, [lp_bonus(a) for a in range(n_actions)])
        ties = np.flatnonzero(best == best.max())
        return int(ties[0] if len(ties) == 1 else ties[int(rng.integers(len(ties)))]), self.calls

    def act(self, obs):
        if self._attached_id is None:
            raise RuntimeError("Agent.act() called before Agent.attach(body)")
        bundle, L = self._bundles[self._attached_id], self._L
        senses, needs = np.array(obs.senses, np.float64), np.array(obs.needs, np.float64)
        dneeds = np.zeros_like(needs) if self.prev_needs is None or self.prev_needs.shape != needs.shape else needs - self.prev_needs
        prev, h_prev = self.prev_action, self.h
        prev = -1 if prev is None or not 0 <= prev < bundle.n_actions else prev
        L.pb_act(self._c, self._cbody[self._attached_id], int(self.learning), prev, _p(senses), _p(dneeds), _p(h_prev), _p(self.h_slow), _p(self._hn), _p(self._hsn))
        h, h_slow = self._hn.copy(), self._hsn.copy()
        region = bundle.lp.region(h_slow) if self.learning else None
        pull = (lambda a: bundle.lp.bonus(region, a)) if region is not None else (lambda a: 0.0)
        chosen = int(self.plan_fn(h, bundle.n_actions, bundle.adapter.act_emb, None, None, needs, pull, self.cfg, self.rng)[0])
        self._pending = {"body_id": self._attached_id, "h_prev": h_prev, "prev": prev, "dneeds": dneeds, "z": h, "region": region}
        self.h, self.h_slow, self.prev_action, self.prev_needs, self.z, self.region = h, h_slow, chosen, needs, h, region
        return chosen

    def learn(self, obs_before, a, obs_after):
        if not self.learning:
            raise RuntimeError("Agent.learn() must not be called while self.learning is False")
        if self._pending is None:
            raise RuntimeError("Agent.learn() called without a preceding Agent.act()")
        p, self._pending = self._pending, None
        bundle, L, cfg, rng = self._bundles[p["body_id"]], self._L, self.cfg, self.rng
        s, n = np.array(obs_before.senses, np.float64), np.array(obs_before.needs, np.float64)
        s2, n2 = np.array(obs_after.senses, np.float64), np.array(obs_after.needs, np.float64)
        dneeds = n2 - n
        L.pb_learn1(self._c, self._cbody[p["body_id"]], a, _p(p["z"]), _p(s2), _p(dneeds), _p(self._za), _p(self._errs))
        err_m, e_a, e_b = map(float, self._errs)
        if not np.isfinite(err_m + e_a + e_b):
            raise ValueError(f"an error is not finite: {err_m}, {e_a}, {e_b}")
        sig = bundle.lp.observe(p["region"], a, e_a, e_b) if p["region"] is not None else 0.0
        body = cfg.reward_scale * (felt(n) - felt(n2))
        terminal = bool(obs_after.done and float(np.max(n2)) >= 1.0 - 1e-09)
        L.pb_learn2(self._c, a, p["prev"], terminal, body + sig, 0.001 + err_m + abs(body), _p(s), _p(p["dneeds"]), _p(p["h_prev"]), _p(n), _p(s2), _p(n2), _p(self._sizes))
        recent, whole = map(int, self._sizes)
        k = cfg.replay_batch
        old = rng.random(k) < cfg.replay_old_share  # the draws of Replay.sample and Replay.sample_uniform, in their order
        m = int(old.sum())
        u = rng.random(m) if m else np.zeros(1)
        rec = rng.integers(0, recent, size=k - m) if m < k else np.zeros(1, np.int64)
        uni = rng.integers(0, whole, size=k)
        L.pb_learn3(self._c, k, _p(old), _p(u), _p(rec), _p(uni))
        self.last_z_after, self.last_err_m, self.last_lp_sig = self._za.copy(), err_m, sig
