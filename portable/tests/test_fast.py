"""The C++ engine (portable/fast) is the same brain as the Python one: same choices, same weights up to rounding."""

import dataclasses

import numpy as np
import pytest

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config, before_here
from portable.core.imagine import plan
from portable.fast import build
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld

try:
    if not build.LIB.exists() or build.LIB.stat().st_mtime < (build.HERE / "core.cpp").stat().st_mtime:
        build.build()
except RuntimeError as e:
    pytest.skip(str(e), allow_module_level=True)

from portable.fast.engine import FastAgent  # noqa: E402


def live(cls, worlds, steps, cfg=Config(), seed=3, learn=True):
    ag, out = cls(cfg, np.random.default_rng(seed)), []
    for w, n in zip(worlds, steps):
        ag.attach(w)
        obs, k = check_obs(w.reset(seed), w), 0
        for _ in range(n):
            a = ag.act(obs)
            nxt = check_obs(w.step(a), w)
            if learn:
                ag.learn(obs, a, nxt)
            out.append((a, ag.region or 0, ag.last_err_m, ag.last_lp_sig, *ag.z, *ag.h_slow))
            obs = nxt
            if obs.done:
                k += 1
                obs = check_obs(w.reset(seed * 100 + k), w)
    return ag, np.array(out)


def weights(ag):
    out = {**ag.encoder.gru.params, **{f"m.{k}": v for k, v in ag.model.params.items()}, **{f"v.{k}": v for k, v in ag.value.params.items()},
           **{f"s.{k}": v for k, v in ag.encoder.slow["gru"].items()}}
    for i, b in ag._bundles.items():
        for name, part in (("a", b.adapter.params), ("as", b.adapter.slow_inp), ("h", b.head.params), ("m", b.model.params), ("v", b.value.params), ("pa", b.heads.action.params), ("pb", b.heads.blind.params)):
            out |= {f"{i}.{name}.{k}": v for k, v in part.items()}
    return out


@pytest.mark.parametrize("make, cfg", [
    (lambda: [ButtonWorld()], Config()),
    (lambda: [SnakeWorld(life=60)], Config()),
    (lambda: [ButtonWorld(), SnakeWorld(life=60)], Config()),  # the same brain moved to a new body
    (lambda: [ButtonWorld(), SnakeWorld(life=60)], before_here()),  # Bob until 26 Dec 2026
    (lambda: [ButtonWorld(), SnakeWorld(life=60)], dataclasses.replace(Config(), relive="half")),
    (lambda: [ButtonWorld(), SnakeWorld(life=60)], dataclasses.replace(Config(), relive="even", own_knowhow=False)),
    (lambda: [ButtonWorld()], dataclasses.replace(Config(), replay_size=120, lp_wake="stale", lp_stale_t=20)),  # a full small memory
    (lambda: [ButtonWorld()], dataclasses.replace(Config(), replay_size=540, budget=17, top_k=2)),  # memory with an old pool; budget runs out
])
def test_same_choices_and_same_weights(make, cfg):
    n = [700] if len(make()) == 1 else [250, 250]
    (a, x), (f, y) = live(Agent, make(), n, cfg), live(FastAgent, make(), n, cfg)
    assert np.array_equal(x[:, :2], y[:, :2])
    assert np.nanmax(np.abs(x - y)) < 1e-10
    p, q = weights(a), weights(f)
    assert p.keys() == q.keys() and max(np.abs(p[k] - q[k]).max() for k in p) < 1e-10


@pytest.mark.parametrize("size", [5000, 560])  # a memory with room, and one that has to let old moments go
def test_same_when_he_goes_away_and_comes_home(size):
    cfg, out = dataclasses.replace(Config(), replay_size=size), []
    for cls in (Agent, FastAgent):
        a, b = SnakeWorld(life=60), ButtonWorld()
        out.append(live(cls, [a, b, a], [260, 260, 260], cfg))
    (a, x), (f, y) = out
    assert np.array_equal(x[:, :2], y[:, :2]) and np.nanmax(np.abs(x - y)) < 1e-10
    p, q = weights(a), weights(f)
    assert p.keys() == q.keys() and max(np.abs(p[k] - q[k]).max() for k in p) < 1e-10
    assert a._bundles[0].model is a.model and a._bundles[1].model is not a.model and a._bundles[1].value is not a.value


def test_a_body_he_is_not_in_keeps_its_know_how_only_by_reliving():
    a, b = SnakeWorld(life=60), ButtonWorld()
    ag, _ = live(Agent, [a], [120], dataclasses.replace(Config(), replay_batch=0))
    before = {k: v.copy() for k, v in ag._bundles[0].model.params.items()}
    ag.attach(b)
    obs = check_obs(b.reset(0), b)
    for _ in range(40):
        c = ag.act(obs)
        nxt = check_obs(b.step(c), b)
        ag.learn(obs, c, nxt)
        obs = nxt
    assert all(np.array_equal(before[k], v) for k, v in ag._bundles[0].model.params.items())


def test_no_learning_changes_no_weight():
    f, _ = live(FastAgent, [ButtonWorld()], [40])
    before = {k: v.copy() for k, v in weights(f).items()}
    f.learning = False
    w = ButtonWorld()
    f.attach(w)
    obs = check_obs(w.reset(1), w)
    after_attach = weights(f)
    for _ in range(40):
        obs = check_obs(w.step(f.act(obs)), w)
    assert all(np.array_equal(before[k], after_attach[k]) for k in before)


def test_plan_scores_match_the_python_planner():
    f, _ = live(FastAgent, [ButtonWorld()], [120])
    b, g = f._bundles[f._attached_id], np.random.default_rng(0)

    class View:
        def predict(self, z, e):
            return f.model.predict(z, e, b.head)

    for _ in range(50):
        z, needs, bonus = g.normal(size=24) * 0.5, g.random(1), g.random(5) * 3
        a, calls = plan(z, 5, b.adapter.act_emb, View(), f.value, needs, lambda i: bonus[i], f.cfg, np.random.default_rng(0))
        s = f.scores(z, needs, bonus)
        assert int(np.argmax(s)) == a and f.calls == calls


def test_equal_scores_are_drawn_with_the_brains_own_dice():
    f = FastAgent(Config(), np.random.default_rng(0))
    f.attach(ButtonWorld())
    f.scores = lambda z, needs, bonus: np.array([1.0, 2.0, 2.0, 0.0, 2.0])
    f.calls = 0
    g = np.random.default_rng(9)
    want = [[1, 2, 4][int(i)] for i in [np.random.default_rng(9).integers(3)]]
    assert f.fast_plan(None, 5, None, None, None, None, lambda a: 0.0, f.cfg, g)[0] == want[0]
