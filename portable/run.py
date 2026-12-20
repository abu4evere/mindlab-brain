"""The life loop (plan v1, Task 10; controller ruling R18).

`run_life` drives one `Agent` through one `Body`'s life: attach the
body, reset it, then alternate `agent.act` / `body.step` / `agent.learn`
until the body reports `done` or `max_steps` is reached. The agent is
never told the life ended (global constraint: "the agent has no reset")
-- this loop is the only place that watches `obs.done`, and it never
calls anything on the agent to signal that a life ended or that a body
changed (ruling R18).

Every observation this loop receives, from `body.reset` and from
`body.step` alike, is passed through `body.check_obs` (Review Focus 2)
before the agent ever sees it, so a buggy body's out-of-range or NaN
values are rejected here with a clear error rather than silently
learned from.
"""

from __future__ import annotations

import numpy as np

from portable.agent import Agent
from portable.body import Body, check_obs, felt


def run_life(
    agent: Agent,
    body: Body,
    seed: int,
    learn: bool = True,
    max_steps: int | None = None,
) -> dict:
    """Run one life of `body` with `agent`.

    Body-identity rule (finding I4, see `Body`'s own docstring): `agent`
    keys its per-body state by `body`'s object identity, so calling this
    in a loop like `for k in range(n): run_life(agent, MyWorld(), k)`
    silently hands the agent a fresh, newborn `Body` object -- and so a
    fresh, newborn adapter -- every single life, instead of letting it
    learn across lives, while also growing the agent's bundle table
    without bound. Reuse one `Body` object per body across every life
    you run it through; construct a new one only to mean an actually
    different body.

    Returns a JSON-ready dict (ruling R18): `steps` (int), `survived`
    (bool: the body's loop ended by `done`, with every need below 1.0 on
    that final observation -- `max(needs) < 1.0 - 1e-9`, never true if
    the loop instead stopped at `max_steps`), `felt_mean` (float: the
    mean felt badness over every step actually taken, computed from the
    observation *after* each step), `meals` (int: the count of steps on
    which any need fell from the step before), `model_err` (float: the
    mean of `agent.learn`'s own model error over the life, `nan` when
    `learn` is `False`), `lp_mean` (float: the mean learning-progress
    signal over the life, `0.0` when `learn` is `False`).
    """

    agent.learning = learn
    agent.attach(body)

    obs = check_obs(body.reset(seed), body)

    steps = 0
    felt_sum = 0.0
    meals = 0
    err_sum = 0.0
    err_n = 0
    lp_sum = 0.0
    lp_n = 0
    final_needs = np.asarray(obs.needs, dtype=np.float64)
    reached_done = False

    while max_steps is None or steps < max_steps:
        a = agent.act(obs)
        obs2 = check_obs(body.step(a), body)

        if learn:
            agent.learn(obs, a, obs2)
            err_sum += agent.last_err_m
            err_n += 1
            lp_sum += agent.last_lp_sig
            lp_n += 1

        steps += 1

        needs_before = np.asarray(obs.needs, dtype=np.float64)
        needs_after = np.asarray(obs2.needs, dtype=np.float64)
        felt_sum += felt(needs_after)
        if np.any(needs_after < needs_before - 1e-12):
            meals += 1

        final_needs = needs_after
        reached_done = bool(obs2.done)
        obs = obs2

        if obs2.done:
            break

    survived = bool(
        steps > 0 and reached_done and float(np.max(final_needs)) < 1.0 - 1e-9
    )
    felt_mean = float(felt_sum / steps) if steps > 0 else 0.0

    if learn:
        model_err = float(err_sum / err_n) if err_n > 0 else float("nan")
        lp_mean = float(lp_sum / lp_n) if lp_n > 0 else 0.0
    else:
        model_err = float("nan")
        lp_mean = 0.0

    return {
        "steps": steps,
        "survived": survived,
        "felt_mean": felt_mean,
        "meals": meals,
        "model_err": model_err,
        "lp_mean": lp_mean,
    }
