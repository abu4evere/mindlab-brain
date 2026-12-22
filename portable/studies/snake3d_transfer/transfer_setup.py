"""Controlled 2D -> 3D transfer pairing helper.

Carries over ONLY the 6,777 learned shared core weights (`encoder.gru`,
`model`, `value`) from a 2D-trained `Agent` into a fresh `Agent`. Clears
replay, recurrent state, and optimizers, and gives both `transfer` and `fresh`
arms bit-for-bit identically initialized 3D body interfaces (`Adapter`,
`NeedHead`, `ProgressHeads`, `LearningProgress`) and identical 3D RNG seeds.
"""

from __future__ import annotations

import numpy as np

from portable.agent import Agent
from portable.config import Config
from portable.core import nn as nn_mod
from portable.worlds.snake3d import Snake3DWorld


def _copy_params(dst_params: dict[str, np.ndarray], src_params: dict[str, np.ndarray]) -> None:
    if set(dst_params.keys()) != set(src_params.keys()):
        raise AssertionError("Parameter key mismatch during shared-weight transfer")
    for k, v in src_params.items():
        if dst_params[k].shape != v.shape:
            raise AssertionError(f"Shape mismatch on {k}: {dst_params[k].shape} vs {v.shape}")
        dst_params[k][...] = v


def param_breakdown(agent: Agent) -> dict[str, int]:
    """Return exact `(shared, body, total)` and per-module parameter counts."""
    if agent._attached_id is None:
        raise RuntimeError("Agent must be attached before calling param_breakdown")
    b = agent._bundles[agent._attached_id]
    shared_mods = {
        "encoder.gru": agent.encoder.gru,
        "model": agent.model,
        "value": agent.value,
    }
    body_mods = {
        "adapter": b.adapter,
        "head": b.head,
        "heads.action": b.heads.action,
        "heads.blind": b.heads.blind,
    }
    per_mod = {name: nn_mod.n_params([mod]) for name, mod in {**shared_mods, **body_mods}.items()}
    shared = sum(per_mod[k] for k in shared_mods)
    body = sum(per_mod[k] for k in body_mods)
    return {"shared": shared, "body": body, "total": shared + body, **per_mod}


def make_paired_3d_agents(
    trained_2d_agent: Agent,
    body_init_seed: int,
    run_seed: int,
    board_type: str = "cross_layer",
    life: int = 600,
) -> tuple[Agent, Agent, Snake3DWorld, Snake3DWorld]:
    """Return `(transfer_agent, fresh_agent, world_transfer, world_fresh)` ready
    for matched 3D Snake evaluation."""

    cfg = Config()
    fresh_agent = Agent(cfg, np.random.default_rng(body_init_seed))
    transfer_agent = Agent(cfg, np.random.default_rng(body_init_seed))

    # Copy ONLY the learned shared core weights into transfer_agent;
    # fresh_agent keeps its own untrained shared core weights.
    _copy_params(transfer_agent.encoder.gru.params, trained_2d_agent.encoder.gru.params)
    for k, v in transfer_agent.encoder.gru.params.items():
        transfer_agent.encoder.slow["gru"][k][...] = v
    _copy_params(transfer_agent.model.params, trained_2d_agent.model.params)
    _copy_params(transfer_agent.value.params, trained_2d_agent.value.params)

    # Clear recurrent state, BPTT window, and tape in both (fresh already clean,
    # explicit for symmetry).
    for ag in (transfer_agent, fresh_agent):
        ag.h.fill(0.0)
        ag.h_slow.fill(0.0)
        ag.z.fill(0.0)
        ag.prev_action = None
        ag.prev_needs = None
        ag.region = None
        ag._pending = None
        ag.encoder._window = []
        ag.encoder._window_h0 = None
        ag.encoder.gru.clear_tape()

    world_t = Snake3DWorld(board_type=board_type, life=life)
    world_f = Snake3DWorld(board_type=board_type, life=life)

    # Attach with identical body_init_seed RNG so both 3D body interfaces are
    # bit-for-bit identically initialized.
    transfer_agent.rng = np.random.default_rng(body_init_seed)
    fresh_agent.rng = np.random.default_rng(body_init_seed)
    transfer_agent.attach(world_t)
    fresh_agent.attach(world_f)

    # Set identical 3D runtime RNGs for planning & replay sampling.
    for ag in (transfer_agent, fresh_agent):
        ag.rng = np.random.default_rng(run_seed)
        ag.replay.rng = np.random.default_rng(run_seed)

    return transfer_agent, fresh_agent, world_t, world_f
