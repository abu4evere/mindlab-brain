"""Short imagination: a pruned look-ahead planner (plan v1, Task 9; design
v2, section 9, and the controller's ruling R16 below).

Before acting, the agent imagines: from the current situation code `z` it
tries every anonymous action once in the learned `ActionModel`, follows the
best few forward up to `cfg.depth` steps, scores each imagined path by the
predicted relief of the body's needs plus a learning-progress bonus for the
very first action plus the learned `Value` at the path's end, and returns
the first action of the best path. A fixed budget of model calls per real
step (`cfg.budget`) caps the search, so the planner's cost never grows with
how far it looks, only with how many actions a body happens to have.

The planner never sees a region, a world or an action's meaning -- only
`z`, `needs`, the per-action embeddings `act_emb` (fixed width, body-
independent, Global Constraints: "never branch on an action index, a sense
channel or a need by position or name"), and three callables
(`model.predict`, `value.v`, `lp_bonus`). `lp_bonus(a)` is the only place a
body's learning progress reaches this module; the caller (`agent.py`, Task
10) closes over whatever region it is tracking progress for, so
`imagine.py` itself never branches on, or even knows, what a region is
(controller ruling R1, carried into this task's ruling R16).

Controller ruling R16 settles everything this file does that the Task 9
brief itself left open:
- signature `plan(z, n_actions, act_emb, model, value, needs, lp_bonus,
  cfg, rng) -> (int, int)`, the second element being the number of model
  calls spent;
- predicted needs after a step: `n' = clip(n + dneeds, 0, 1)`;
- a path's score (`D` = its length, `1 <= D <= cfg.depth`):
      score = sum_{d=0}^{D-1} gamma**d * reward_scale * (felt(n_d) - felt(n_{d+1}))
              + lp_bonus(a0) + gamma**D * v(z_D)
  -- the relief sum is discounted step by step, `lp_bonus` is added exactly
  once (for the path's first action `a0`), and the value at the path's end
  is discounted by `gamma**D`;
- beam search: depth 1 tries every action once (an rng-chosen subset of
  size `cfg.budget` instead, when `n_actions >= cfg.budget`), keeps the
  best `cfg.top_k` nodes as the frontier; each deeper level, up to
  `cfg.depth`, expands the frontier (in descending score order) by trying
  every action from each node, one model call per child, stopping the
  instant the budget is reached; the next frontier is the best `cfg.top_k`
  children; the model is never called more than `cfg.budget` times in
  total;
- a first action's score is the *best* path score found starting from it,
  at any depth reached -- an action that was tried but never expanded past
  depth 1 (because it did not make a `top_k` cut, or because the budget
  ran out first) simply keeps its depth-1 score;
- exact ties among the best first actions are broken uniformly by `rng`;
- `n_actions == 1` still runs end to end (no empty argmax anywhere): the
  two shape checks below (`n_actions >= 1`, `act_emb.shape[0] ==
  n_actions`) are the only validation this module does. The rest of the
  contract (`needs` in `[0, 1]`, `z` of length `cfg.d_z`) is validated
  upstream, by `body.check_obs` and by `model`/`value` themselves.
"""

from __future__ import annotations

from typing import Callable, Protocol

import numpy as np

from portable.body import felt
from portable.config import Config


class _ModelLike(Protocol):
    def predict(self, z: np.ndarray, a_emb: np.ndarray) -> tuple[np.ndarray, np.ndarray]: ...


class _ValueLike(Protocol):
    def v(self, z: np.ndarray) -> float: ...


class _Node:
    """One imagined situation at the end of some prefix of a path, kept
    only long enough to score it and maybe extend it one more step.

    `accum_reward` is the discounted relief sum for the steps already
    taken (the score formula's `sum_{d=0}^{D-1} ...` term, `D = depth`);
    `score` is `accum_reward + lp_bonus(first_action) + gamma**depth *
    v(z)` -- the path's score *if it stopped here*, used both to rank
    nodes for the beam and as that first action's running best.
    """

    __slots__ = ("z", "needs", "first_action", "depth", "accum_reward", "score")

    def __init__(
        self,
        z: np.ndarray,
        needs: np.ndarray,
        first_action: int,
        depth: int,
        accum_reward: float,
        score: float,
    ) -> None:
        self.z = z
        self.needs = needs
        self.first_action = first_action
        self.depth = depth
        self.accum_reward = accum_reward
        self.score = score


def _imagine_step(
    *,
    z: np.ndarray,
    needs: np.ndarray,
    first_action: int,
    depth: int,
    accum_reward: float,
    a: int,
    act_emb: np.ndarray,
    model: _ModelLike,
    value: _ValueLike,
    lp_bonus: Callable[[int], float],
    cfg: Config,
) -> _Node:
    """Imagine one more step (action `a`) from `(z, needs)`, and build the
    resulting node. `depth`/`accum_reward` describe the prefix *before*
    this step (`0`/`0.0` for a path's very first step); `first_action` is
    the lineage's root action, carried through unchanged.
    """

    z_next, dneeds = model.predict(z, act_emb[a])
    n_next = np.clip(needs + dneeds, 0.0, 1.0)
    step_reward = cfg.reward_scale * (felt(needs) - felt(n_next))

    new_depth = depth + 1
    new_accum = accum_reward + (cfg.gamma**depth) * step_reward
    score = new_accum + lp_bonus(first_action) + (cfg.gamma**new_depth) * value.v(z_next)
    return _Node(z_next, n_next, first_action, new_depth, new_accum, score)


def plan(
    z: np.ndarray,
    n_actions: int,
    act_emb: np.ndarray,
    model: _ModelLike,
    value: _ValueLike,
    needs: np.ndarray,
    lp_bonus: Callable[[int], float],
    cfg: Config,
    rng: np.random.Generator,
) -> tuple[int, int]:
    """Imagine up to `cfg.depth` steps ahead, spending at most `cfg.budget`
    model calls, and return `(chosen_first_action, calls_spent)`.
    """

    if n_actions < 1:
        raise ValueError(f"n_actions must be >= 1, got {n_actions}")
    if act_emb.shape[0] != n_actions:
        raise ValueError(
            f"act_emb has {act_emb.shape[0]} rows, expected n_actions={n_actions}"
        )
    # Before-freeze minor 5c (final review): cfg.budget == 0 used to reach
    # `max(best_score.values())` on an empty dict below and raise an
    # opaque ValueError from deep inside `plan` with no indication the
    # actual problem was the Config itself. depth/top_k < 1 are just as
    # nonsensical (a plan that looks 0 steps ahead, or keeps 0 nodes in
    # its beam, can never produce a chosen action either) so all three
    # are checked together, with a clear message, before any model call.
    if cfg.budget < 1:
        raise ValueError(f"cfg.budget must be >= 1, got {cfg.budget}")
    if cfg.top_k < 1:
        raise ValueError(f"cfg.top_k must be >= 1, got {cfg.top_k}")
    if cfg.depth < 1:
        raise ValueError(f"cfg.depth must be >= 1, got {cfg.depth}")

    calls = 0

    # Depth 1: every action once, or a budgeted random subset when there
    # are at least as many actions as the whole budget allows.
    if n_actions >= cfg.budget:
        first_actions = rng.choice(n_actions, size=cfg.budget, replace=False)
    else:
        first_actions = np.arange(n_actions)

    best_score: dict[int, float] = {}
    frontier: list[_Node] = []
    for raw_a in first_actions:
        a = int(raw_a)
        node = _imagine_step(
            z=z,
            needs=needs,
            first_action=a,
            depth=0,
            accum_reward=0.0,
            a=a,
            act_emb=act_emb,
            model=model,
            value=value,
            lp_bonus=lp_bonus,
            cfg=cfg,
        )
        calls += 1
        frontier.append(node)
        best_score[a] = node.score

    frontier.sort(key=lambda n: n.score, reverse=True)
    frontier = frontier[: cfg.top_k]

    depth = 1
    while depth < cfg.depth and calls < cfg.budget and frontier:
        frontier.sort(key=lambda n: n.score, reverse=True)
        children: list[_Node] = []
        budget_hit = False
        for parent in frontier:
            for a in range(n_actions):
                if calls >= cfg.budget:
                    budget_hit = True
                    break
                child = _imagine_step(
                    z=parent.z,
                    needs=parent.needs,
                    first_action=parent.first_action,
                    depth=parent.depth,
                    accum_reward=parent.accum_reward,
                    a=a,
                    act_emb=act_emb,
                    model=model,
                    value=value,
                    lp_bonus=lp_bonus,
                    cfg=cfg,
                )
                calls += 1
                children.append(child)
                prev = best_score.get(child.first_action)
                if prev is None or child.score > prev:
                    best_score[child.first_action] = child.score
            if budget_hit:
                break

        children.sort(key=lambda n: n.score, reverse=True)
        frontier = children[: cfg.top_k]
        depth += 1

    best = max(best_score.values())
    candidates = sorted(a for a, s in best_score.items() if s == best)
    if len(candidates) == 1:
        chosen = candidates[0]
    else:
        chosen = candidates[int(rng.integers(len(candidates)))]

    return chosen, calls
