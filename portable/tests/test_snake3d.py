"""Tests for Snake3DWorld and the 2D -> 3D transfer pairing setup."""

from __future__ import annotations

import numpy as np
import pytest

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.run import run_life
from portable.studies.snake3d_transfer.transfer_setup import (
    make_paired_3d_agents,
    param_breakdown,
)
from portable.worlds.snake import SnakeWorld
from portable.worlds.snake3d import Snake3DWorld


def test_snake3d_contract_and_determinism():
    w1 = Snake3DWorld(board_type="cross_layer")
    w2 = Snake3DWorld(board_type="cross_layer")
    assert w1.n_senses == 30
    assert w1.n_needs == 1
    assert w1.n_actions == 5

    o1 = check_obs(w1.reset(7), w1)
    o2 = check_obs(w2.reset(7), w2)
    assert np.array_equal(o1.senses, o2.senses)
    assert np.array_equal(o1.needs, o2.needs)
    assert o1.done is False

    rng = np.random.default_rng(99)
    for _ in range(40):
        if o1.done:
            break
        a = int(rng.integers(5))
        o1 = check_obs(w1.step(a), w1)
        o2 = check_obs(w2.step(a), w2)
        assert np.array_equal(o1.senses, o2.senses)
        assert np.array_equal(o1.needs, o2.needs)
        assert o1.done == o2.done

    w3 = Snake3DWorld(life=4)
    o = w3.reset(1)
    while not o.done:
        o = w3.step(1)
    with pytest.raises(RuntimeError):
        w3.step(1)


def test_snake3d_vertical_rays_and_occlusion():
    w = Snake3DWorld(size=10, layers=3, n_apples=1)
    w.reset(0)
    # Head on middle layer z=1 at (1, 5, 5), body at (2, 5, 5) above it
    w.heading = 0
    w.snake = [(1, 5, 5), (2, 5, 5), (2, 6, 5)]
    # Apple at (0, 5, 5) directly below head (dist 1)
    w.apples = [(0, 5, 5)]
    obs = w._obs()

    # Ray 8 = up (dz=+1): sees body at (2, 5, 5) dist 1 -> [0, 1.0, 0]
    assert np.allclose(obs.senses[24:27], [0.0, 1.0, 0.0])
    # Ray 9 = down (dz=-1): sees apple at (0, 5, 5) dist 1 -> [0, 0, 1.0]
    assert np.allclose(obs.senses[27:30], [0.0, 0.0, 1.0])

    # Clear body above and check ceiling at z=3 (dist 2 from z=1 -> 0.5)
    w.snake = [(1, 5, 5), (1, 6, 5), (1, 7, 5)]
    obs2 = w._obs()
    assert np.allclose(obs2.senses[24:27], [0.5, 0.0, 0.0])


def test_snake3d_vertical_movement_and_ceiling_floor_death():
    w = Snake3DWorld(size=10, layers=3, n_apples=1)
    w.reset(0)
    w.heading = 1  # East
    w.snake = [(1, 5, 5), (1, 5, 4), (1, 5, 3)]
    w.apples = [(2, 5, 5)]

    # Action 3 = step up onto (2, 5, 5) eating the apple
    o1 = w.step(3)
    assert o1.done is False
    assert w.snake[0] == (2, 5, 5)
    assert w.heading == 1
    assert w.apples_eaten == 1
    assert w.first_other_layer_apple_step == 1
    assert w.layer_changes == 1

    # Another step up from z=2 hits ceiling -> wall death
    o2 = w.step(3)
    assert o2.done is True
    assert w.death_reason == "wall"
    assert o2.needs[0] == pytest.approx(1.0)

    # Step down twice from z=1 hits floor -> wall death
    w2 = Snake3DWorld(size=10, layers=3, n_apples=1)
    w2.reset(0)
    w2.snake = [(1, 5, 5), (1, 5, 4), (1, 5, 3)]
    w2.apples = [(0, 0, 0)]
    assert w2.step(4).done is False
    assert w2.snake[0] == (0, 5, 5)
    o_floor = w2.step(4)
    assert o_floor.done is True
    assert w2.death_reason == "wall"


def test_snake3d_distance_matched_boards():
    for s in range(50):
        wc = Snake3DWorld(board_type="cross_layer")
        ws = Snake3DWorld(board_type="same_layer")
        wc.reset(s)
        ws.reset(s)
        assert wc.heading == ws.heading
        assert wc.first_apple_step is None and ws.first_apple_step is None
        assert all(z != 1 for (z, _r, _c) in wc.apples)
        assert all(z == 1 for (z, _r, _c) in ws.apples)

        dmap = Snake3DWorld.shortest_legal_move_map(wc.size, wc.layers, 1, wc.heading)
        dists_c = sorted(dmap[cell] for cell in wc.apples)
        dists_s = sorted(dmap[cell] for cell in ws.apples)
        assert dists_c == dists_s
        assert min(dists_c) == min(dists_s)


def test_snake3d_transfer_setup_and_smoke_run():
    cfg = Config()
    a2d = Agent(cfg, np.random.default_rng(10))
    w2d = SnakeWorld(size=10, n_apples=2, life=40)
    for k in range(2):
        run_life(a2d, w2d, seed=10 + k, learn=True, max_steps=40)

    t_ag, f_ag, wt, wf = make_paired_3d_agents(
        a2d, body_init_seed=777, run_seed=888, board_type="cross_layer", life=30
    )

    # Shared weights copied from 2D agent; fresh differs from 2D agent
    for mod_2d, mod_t, mod_f in (
        (a2d.encoder.gru, t_ag.encoder.gru, f_ag.encoder.gru),
        (a2d.model, t_ag.model, f_ag.model),
        (a2d.value, t_ag.value, f_ag.value),
    ):
        for k in mod_2d.params:
            assert np.array_equal(mod_t.params[k], mod_2d.params[k])
            assert not np.array_equal(mod_f.params[k], mod_2d.params[k])

    # 3D body interfaces initialized bit-for-bit identically
    bt = t_ag._bundles[t_ag._attached_id]
    bf = f_ag._bundles[f_ag._attached_id]
    for mt, mf in (
        (bt.adapter, bf.adapter),
        (bt.head, bf.head),
        (bt.heads.action, bf.heads.action),
        (bt.heads.blind, bf.heads.blind),
    ):
        for k in mt.params:
            assert np.array_equal(mt.params[k], mf.params[k])

    # Replay, recurrent state, optimizers cleared; RNGs matched
    assert len(t_ag.replay) == 0 and len(f_ag.replay) == 0
    assert np.all(t_ag.h == 0.0) and np.all(t_ag.z == 0.0)
    assert t_ag.value.opt.t == 0 and t_ag.model.opt.t == 0 and t_ag.encoder._opt is None
    assert t_ag.rng.bit_generator.state == f_ag.rng.bit_generator.state

    counts = param_breakdown(t_ag)
    assert counts["shared"] == 6777

    # Smoke-run both arms on both board types
    run_life(t_ag, wt, seed=1, learn=True, max_steps=30)
    run_life(f_ag, wf, seed=1, learn=True, max_steps=30)
    ws = Snake3DWorld(board_type="same_layer", life=30)
    run_life(t_ag, ws, seed=2, learn=True, max_steps=30)
