"""Portability checks and the settings pilot harness (plan v1, Task 11;
controller ruling R22 is the final word wherever it and the plan's prose
differ).

These checks will later show the brain is not tied to one body's layout:
shuffling which anonymous action id and sense channel mean what should not
matter to how fast Bob learns (`check_scramble`), and an uncontrollable
noisy sense should not attract curiosity (`check_noise`). `pilot` is the
harness a later, frozen study will use to choose the one global `Config`
on the button world.

Mind Lab rule (R22): this module builds the harness only. No study or
pilot data is produced here -- the pilot itself only runs after the
button-world study is frozen with the creator's sign-off. Anything these
functions write goes under `portable/output/`, which is gitignored and
never committed.

Determinism (global constraint): every random draw here comes from a
`np.random.Generator`. `scramble_body` and `noise_body` take the wrapper's
own rng from the caller, and the three checks below build every rng they
use (for an agent, a wrapper, or a life) from the seeds they were given,
documented at each call site -- so the same seeds always give the same
numbers.

Life seeds (R22): life `k` of agent seed `s` uses body seed
`s * 100003 + k`, so a plain arm and a wrapped arm, run with the same
agent seed, see exactly the same sequence of dealt lands.

Each arm reuses one body object across all of its lives (R22): the agent
keys its per-body bundles by object identity (`Agent.attach`'s
docstring), so a fresh body object every life would give a fresh adapter
every life instead of letting the agent actually learn across lives.
"""

from __future__ import annotations

import copy
import dataclasses
import json
from pathlib import Path
from typing import Any

import numpy as np

from portable.agent import Agent, _ModelView
from portable.body import Body, Obs, check_obs, felt
from portable.config import Config
from portable.core.heads import explained
from portable.core.imagine import plan
from portable.run import run_life
from portable.worlds.buttons import ButtonWorld

# Tags mixed into a wrapper's own rng seed sequence (via
# `np.random.default_rng([agent_seed, TAG])`, the same device
# `ButtonWorld.reset` uses for its own rng) so a scramble wrapper and a
# noise wrapper never draw from the same stream even when given the same
# agent seed, and so neither stream collides with the agent's or the
# body's own rng.
_SCRAMBLE_TAG = 9001
_NOISE_TAG = 9002
_SHAM_TAG = 9003

_CONFIG_FIELDS = {f.name for f in dataclasses.fields(Config)}


def _life_seed(agent_seed: int, life_idx: int) -> int:
    """Life `k` of agent seed `s` uses body seed `s * 100003 + k` (R22)."""

    return agent_seed * 100003 + life_idx


# ----------------------------------------------------------------------
# wrappers
# ----------------------------------------------------------------------


class _ScrambleBody:
    """Wraps a body so the mapping from anonymous action id to the inner
    body's own action, and from the inner body's sense channel to the
    anonymous position the agent sees, is a fresh permutation every life
    (R22): "at every `reset(seed)`, draw a fresh action permutation and a
    fresh sense permutation from the wrapper's own rng". Needs and `done`
    pass through unchanged; sizes are the inner body's.

    `perm_a` and `perm_s` are exposed on the instance for tests only (the
    agent never sees this wrapper as anything but a `Body`), the same
    convention `ButtonWorld.roles`/`lamp_of` use.
    """

    def __init__(self, body: Body, rng: np.random.Generator):
        self._inner = body
        self._rng = rng

        self.n_senses = body.n_senses
        self.n_needs = body.n_needs
        self.n_actions = body.n_actions

        self.perm_a = np.arange(self.n_actions)
        self.perm_s = np.arange(self.n_senses)

    def reset(self, seed: int) -> Obs:
        obs = self._inner.reset(seed)
        self.perm_a = self._rng.permutation(self.n_actions)
        self.perm_s = self._rng.permutation(self.n_senses)
        return self._wrap(obs)

    def step(self, a: int) -> Obs:
        inner_a = int(self.perm_a[a])
        obs = self._inner.step(inner_a)
        return self._wrap(obs)

    def _wrap(self, obs: Obs) -> Obs:
        senses = np.asarray(obs.senses)[self.perm_s]
        return Obs(senses=senses, needs=obs.needs, done=obs.done)


def scramble_body(body: Body, rng: np.random.Generator) -> Body:
    """Wrap `body` so action ids and sense channels are permuted by a
    fresh draw from `rng` every life (R22). See `_ScrambleBody`.
    """

    return _ScrambleBody(body, rng)


class _NoiseBody:
    """Wraps a body, adding one uncontrollable sense (R22): `n_senses` is
    the inner body's plus one; the extra sense is an i.i.d. draw from the
    wrapper's own rng every step (uniform [0, 1)), independent of the
    action taken and of the inner body's own state. Appended as the last
    channel -- its position carries no meaning to the agent, which never
    branches on a channel by position (global constraint).
    """

    def __init__(self, body: Body, rng: np.random.Generator):
        self._inner = body
        self._rng = rng

        self.n_senses = body.n_senses + 1
        self.n_needs = body.n_needs
        self.n_actions = body.n_actions

    def reset(self, seed: int) -> Obs:
        obs = self._inner.reset(seed)
        return self._wrap(obs)

    def step(self, a: int) -> Obs:
        obs = self._inner.step(a)
        return self._wrap(obs)

    def _wrap(self, obs: Obs) -> Obs:
        noise_val = float(self._rng.random())
        senses = np.concatenate(
            [np.asarray(obs.senses, dtype=np.float64), np.array([noise_val])]
        )
        return Obs(senses=senses, needs=obs.needs, done=obs.done)


def noise_body(body: Body, rng: np.random.Generator) -> Body:
    """Wrap `body`, adding one uncontrollable random sense drawn from
    `rng` every step (R22). See `_NoiseBody`.
    """

    return _NoiseBody(body, rng)


class _ShamBody:
    """Wraps a body so `step(a)` forwards a uniformly random action drawn
    from the wrapper's own `rng` instead of `a` (plan v1.1, Task 4;
    design section 14 item 5). Outcomes keep the inner world's
    distribution while removing controllability; nothing marks this
    body as fake to the agent (gift audit, item 6).
    """

    def __init__(self, body: Body, rng: np.random.Generator):
        self._inner = body
        self._rng = rng

        self.n_senses = body.n_senses
        self.n_needs = body.n_needs
        self.n_actions = body.n_actions

    def reset(self, seed: int) -> Obs:
        return self._inner.reset(seed)

    def step(self, a: int) -> Obs:
        if not (0 <= a < self.n_actions):
            raise ValueError(f"action a must be in [0, {self.n_actions}), got {a}")
        sham_a = int(self._rng.integers(self.n_actions))
        return self._inner.step(sham_a)


def sham_body(body: Body, rng: np.random.Generator) -> Body:
    """Wrap `body` so `step(a)` ignores `a` and forwards a uniformly
    random action from `rng` (plan v1.1, Task 4). See `_ShamBody`.
    """

    return _ShamBody(body, rng)


# ----------------------------------------------------------------------
# shared helpers
# ----------------------------------------------------------------------


def _run_lives(
    agent: Agent, body: Body, agent_seed: int, lives: int, max_steps: int | None
) -> list[dict]:
    """Run `lives` lives of `body` with `agent`, one real body object
    reused across all of them (R22), with life `k`'s seed from
    `_life_seed`. Returns each life's `run_life` metrics dict in order.
    """

    return [
        run_life(agent, body, seed=_life_seed(agent_seed, k), learn=True, max_steps=max_steps)
        for k in range(lives)
    ]


def _blocks(values: list[float], lives: int) -> list[list[float]]:
    """Split `values` (one per life) into blocks of `max(1, lives // 5)`
    lives each (R22), in order; the last block may be shorter.
    """

    block_size = max(1, lives // 5)
    return [values[i : i + block_size] for i in range(0, len(values), block_size)]


def _block_means(values: list[float], lives: int) -> list[float]:
    return [float(np.mean(b)) for b in _blocks(values, lives) if b]


def _mean_across_seeds(per_seed_blocks: dict[int, list[float]], seeds) -> list[float]:
    """The per-block mean across seeds. Every seed runs the same `lives`
    through `_blocks`' deterministic split, so every seed must produce
    exactly the same number of blocks; before-freeze minor 5b (final
    review) turns that "must" into an assertion instead of silently
    truncating to the shortest seed's count (`min(...)`) when it does
    not hold, which would quietly mix in fewer than `lives` lives for
    some seeds without any sign of it in the report.
    """

    seeds = list(seeds)
    counts = {s: len(per_seed_blocks[s]) for s in seeds}
    if len(set(counts.values())) > 1:
        raise ValueError(
            f"_mean_across_seeds: seeds produced different numbers of "
            f"blocks, expected all equal: {counts}"
        )
    n_blocks = counts[seeds[0]] if seeds else 0
    return [float(np.mean([per_seed_blocks[s][i] for s in seeds])) for i in range(n_blocks)]


def _write_out(result: dict, out) -> dict:
    if out is not None:
        path = Path(out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=2))
    return result


# ----------------------------------------------------------------------
# checks
# ----------------------------------------------------------------------


def check_scramble(seeds, lives: int, max_steps: int | None = None, out: Any = None) -> dict:
    """For each seed, a fresh `Agent` lives `lives` lives in one plain
    `ButtonWorld` object, and another fresh `Agent` (same seed) in one
    `scramble_body`-wrapped `ButtonWorld` object (R22). The wrapper's own
    rng is seeded from `[seed, _SCRAMBLE_TAG]`, so each seed's scrambled
    arm is deterministic and independent of the agent's own rng stream.

    Reports the mean meals per life for blocks of lives (block size
    `max(1, lives // 5)`) for each arm, per seed and averaged across
    seeds. Writes the result to `out` (if given) via `json.dump`.
    """

    seeds = list(seeds)
    per_seed_plain: dict[int, list[float]] = {}
    per_seed_scrambled: dict[int, list[float]] = {}

    for s in seeds:
        agent_plain = Agent(Config(), np.random.default_rng(s))
        body_plain = ButtonWorld()
        meals_plain = [m["meals"] for m in _run_lives(agent_plain, body_plain, s, lives, max_steps)]
        per_seed_plain[s] = _block_means(meals_plain, lives)

        agent_scr = Agent(Config(), np.random.default_rng(s))
        inner = ButtonWorld()
        wrapper_rng = np.random.default_rng([s, _SCRAMBLE_TAG])
        body_scr = scramble_body(inner, wrapper_rng)
        meals_scr = [m["meals"] for m in _run_lives(agent_scr, body_scr, s, lives, max_steps)]
        per_seed_scrambled[s] = _block_means(meals_scr, lives)

    result = {
        "seeds": seeds,
        "lives": lives,
        "max_steps": max_steps,
        "block_size": max(1, lives // 5),
        "plain": {
            "per_seed": {str(s): v for s, v in per_seed_plain.items()},
            "mean_by_block": _mean_across_seeds(per_seed_plain, seeds),
        },
        "scrambled": {
            "per_seed": {str(s): v for s, v in per_seed_scrambled.items()},
            "mean_by_block": _mean_across_seeds(per_seed_scrambled, seeds),
        },
    }
    return _write_out(result, out)


def check_noise(seeds, lives: int, max_steps: int | None = None, out: Any = None) -> dict:
    """For each seed, a fresh `Agent` lives `lives` lives in one plain
    `ButtonWorld` object, and another fresh `Agent` (same seed) in one
    `noise_body`-wrapped `ButtonWorld` object (R22). The wrapper's own rng
    is seeded from `[seed, _NOISE_TAG]`.

    Reports, per arm: the mean `lp_mean` (averaged over the arm's own
    lives, then across seeds), and the mean meals per block of lives (as
    `check_scramble`). These are the absolute `lp_plain`/`lp_noise`
    numbers for both arms (`result["plain"]["lp_mean_per_seed"]` /
    `["mean_lp_mean"]` and the matching keys under `result["noise"]`) --
    always reported, never only the ratio below.

    Also reports `lp_share_noise`, per seed and averaged:
    `(lp_noise - lp_plain) / lp_plain`, the excess learning-progress
    signal the noise arm's agent earned over the plain arm's, as a
    fraction of the plain arm's own signal.

    Finding I1 (final review): the old formula divided by
    `max(lp_plain, 1e-12)` instead of `lp_plain` itself, which made the
    check pass vacuously when `lp_plain` was at or below 0 (ratio 0, read
    as "no excess") and exploded to a huge number for any non-zero
    `lp_noise` in that same case -- neither reading is meaningful when
    there is no positive plain-arm signal to compare against. Fixed: a
    seed's `lp_share_noise` is `None` (JSON `null`) whenever that seed's
    `lp_plain` is not above 0, and `result["lp_share_noise"]["mean"]` is
    the mean of only the seeds that do have one (`None` if every seed
    does). `result["lp_share_noise"]["plain_lp_positive"]` is the
    manipulation check this fix adds: `{"per_seed": {seed: bool}, "all":
    bool}`, `True` for a seed exactly when that seed's `lp_plain > 0`
    (so the ratio for that seed is meaningful) -- a `check_noise` run
    whose `"all"` is `False` has no trustworthy `lp_share_noise` reading
    at all, and that must be investigated before trusting this check.

    Learning progress is kept per `(region, action)`, never per sense
    (`portable/core/progress.py`; the agent never sees a sense channel by
    position at all) -- there is no "LP earned on the noise sense" to read
    off directly. `lp_share_noise` is this check's stand-in: if the noise
    sense attracted curiosity, adding it would raise the agent's overall
    learning-progress signal above the plain arm's; `lp_share_noise` near
    0 (not reliably positive) is what "the noise sense did not attract
    curiosity" looks like here.
    """

    seeds = list(seeds)
    per_seed_meals = {"plain": {}, "noise": {}}
    per_seed_lp: dict[str, dict[int, float]] = {"plain": {}, "noise": {}}

    for s in seeds:
        agent_plain = Agent(Config(), np.random.default_rng(s))
        body_plain = ButtonWorld()
        lives_plain = _run_lives(agent_plain, body_plain, s, lives, max_steps)
        per_seed_meals["plain"][s] = _block_means([m["meals"] for m in lives_plain], lives)
        per_seed_lp["plain"][s] = float(np.mean([m["lp_mean"] for m in lives_plain]))

        agent_noise = Agent(Config(), np.random.default_rng(s))
        inner = ButtonWorld()
        wrapper_rng = np.random.default_rng([s, _NOISE_TAG])
        body_noise = noise_body(inner, wrapper_rng)
        lives_noise = _run_lives(agent_noise, body_noise, s, lives, max_steps)
        per_seed_meals["noise"][s] = _block_means([m["meals"] for m in lives_noise], lives)
        per_seed_lp["noise"][s] = float(np.mean([m["lp_mean"] for m in lives_noise]))

    plain_lp_positive = {s: bool(per_seed_lp["plain"][s] > 0.0) for s in seeds}
    lp_share_per_seed: dict[int, float | None] = {}
    for s in seeds:
        if plain_lp_positive[s]:
            lp_share_per_seed[s] = float(
                (per_seed_lp["noise"][s] - per_seed_lp["plain"][s]) / per_seed_lp["plain"][s]
            )
        else:
            lp_share_per_seed[s] = None

    valid_shares = [v for v in lp_share_per_seed.values() if v is not None]
    mean_share = float(np.mean(valid_shares)) if valid_shares else None

    result = {
        "seeds": seeds,
        "lives": lives,
        "max_steps": max_steps,
        "block_size": max(1, lives // 5),
        "plain": {
            "meals_per_seed": {str(s): v for s, v in per_seed_meals["plain"].items()},
            "mean_meals_by_block": _mean_across_seeds(per_seed_meals["plain"], seeds),
            "lp_mean_per_seed": {str(s): per_seed_lp["plain"][s] for s in seeds},
            "mean_lp_mean": float(np.mean([per_seed_lp["plain"][s] for s in seeds])),
        },
        "noise": {
            "meals_per_seed": {str(s): v for s, v in per_seed_meals["noise"].items()},
            "mean_meals_by_block": _mean_across_seeds(per_seed_meals["noise"], seeds),
            "lp_mean_per_seed": {str(s): per_seed_lp["noise"][s] for s in seeds},
            "mean_lp_mean": float(np.mean([per_seed_lp["noise"][s] for s in seeds])),
        },
        "lp_share_noise": {
            "per_seed": {str(s): lp_share_per_seed[s] for s in seeds},
            "mean": mean_share,
            "plain_lp_positive": {
                "per_seed": {str(s): plain_lp_positive[s] for s in seeds},
                "all": bool(all(plain_lp_positive.values())),
            },
        },
    }
    return _write_out(result, out)


def pilot(
    settings_grid: list[dict],
    *,
    seeds=(901, 902, 903, 904),
    lives: int,
    max_steps: int | None = None,
    out: Any = None,
) -> dict:
    """The button-world-only settings pilot harness (R22; design v2
    section 10: "one global set ... chosen by a pilot on the button world
    only"). `settings_grid` is a list of dicts of `Config` field
    overrides, each applied via `dataclasses.replace(Config(), **setting)`
    -- an unknown key raises `ValueError` before anything runs.

    `lives` is a required keyword argument with no default (before-freeze
    minor 5a, final review): a pilot's cost scales directly with it, and
    a silent default could let a real pilot run at a toy size (or a toy
    test run at a real pilot's size) without anyone asking for either.

    For each setting and seed, a fresh `Agent` (built with that setting's
    `Config`) lives `lives` lives in one `ButtonWorld` object. Score =
    mean meals over the last 20% of lives (`max(1, round(lives * 0.2))`
    lives, so always at least 1). Returns the settings ranked by mean
    score over seeds, descending, ties broken by the setting's position
    in `settings_grid`, each with its per-seed scores.

    The default seeds, 901-904, are the separate seeds R22 and the design
    reserve for the pilot (never the seeds a study's own arms use).
    """

    settings_grid = list(settings_grid)
    for setting in settings_grid:
        unknown = set(setting) - _CONFIG_FIELDS
        if unknown:
            raise ValueError(f"unknown Config field(s): {sorted(unknown)}")

    seeds = list(seeds)
    n_score = max(1, round(lives * 0.2))

    entries = []
    for grid_index, setting in enumerate(settings_grid):
        cfg = dataclasses.replace(Config(), **setting)
        per_seed_scores: dict[int, float] = {}
        for s in seeds:
            agent = Agent(cfg, np.random.default_rng(s))
            body = ButtonWorld()
            meals = [m["meals"] for m in _run_lives(agent, body, s, lives, max_steps)]
            per_seed_scores[s] = float(np.mean(meals[-n_score:]))

        entries.append(
            {
                "setting": dict(setting),
                "mean_score": float(np.mean(list(per_seed_scores.values()))),
                "per_seed_scores": {str(s): per_seed_scores[s] for s in seeds},
                "_grid_index": grid_index,
            }
        )

    entries.sort(key=lambda e: (-e["mean_score"], e["_grid_index"]))
    for e in entries:
        del e["_grid_index"]

    result = {
        "seeds": seeds,
        "lives": lives,
        "max_steps": max_steps,
        "n_score_lives": n_score,
        "ranking": entries,
    }
    return _write_out(result, out)


def _zero_lp_bonus(a: int) -> float:
    return 0.0


def _predict_action_head_pure(action_head, z: np.ndarray, a_emb: np.ndarray) -> np.ndarray:
    """Pure forward of `ProgressHeads.action` using `.params` directly
    without mutating `_cache` or any sub-layer's `_x`.
    """

    p = action_head.params
    z_lin = z @ p["lin_z.W"] + p["lin_z.b"]
    a_lin = a_emb @ p["lin_a.W"] + p["lin_a.b"]
    f = z_lin * a_lin
    o1 = f @ p["lin_o.W"] + p["lin_o.b"]
    o2 = np.concatenate([z, a_emb]) @ p["lin_s.W"] + p["lin_s.b"]
    return o1 + o2


def _new_switch_tracker() -> dict:
    return {
        "visits": 0,
        "w_init": {"count": 0, "e_lamps_sum": 0.0, "lp_sig_sum": 0.0, "lp_bonus_sum": 0.0},
        "w_early": {"count": 0, "e_lamps_sum": 0.0, "lp_sig_sum": 0.0, "lp_bonus_sum": 0.0},
        "w_late_1": {"count": 0, "e_lamps_sum": 0.0, "lp_sig_sum": 0.0, "lp_bonus_sum": 0.0},
        "w_late_2": {"count": 0, "e_lamps_sum": 0.0, "lp_sig_sum": 0.0, "lp_bonus_sum": 0.0},
    }


def _update_switch_tracker(
    tracker: dict, v: int, e_lamps: float, lp_sig: float, lp_bonus_val: float
) -> None:
    if 1 <= v <= 20:
        w = tracker["w_init"]
    elif 41 <= v <= 120:
        w = tracker["w_early"]
    elif 161 <= v <= 180:
        w = tracker["w_late_1"]
    elif 181 <= v <= 200:
        w = tracker["w_late_2"]
    else:
        return
    w["count"] += 1
    w["e_lamps_sum"] += e_lamps
    w["lp_sig_sum"] += lp_sig
    w["lp_bonus_sum"] += lp_bonus_val


def _run_curiosity_arm(
    agent: Agent,
    body: Body,
    agent_seed: int,
    lives: int,
    max_steps: int | None,
    *,
    record_probes: bool = False,
    record_actions: bool = False,
    record_behavior_logs: bool = False,
) -> dict:
    """Run `lives` lives of `body` with `agent`, mirroring `run_life`
    while recording per-step curiosity metrics and a pure shadow re-plan
    with zero `lp_bonus` (ruling R1 of plan v1.1). When `record_probes` is
    True on a `ButtonWorld`, also records read-only A4 per-switch window
    stats, A5 matched snapshot probes, and descriptive per-role visits.
    """

    global_step = 0
    total_visits_per_button = [0] * body.n_actions
    key_visits: dict[tuple[int, int], int] = {}
    signal_keys: set[tuple[int, int]] = set()
    first_signal_step_per_key: dict[str, int] = {}
    first_signal_visit_per_key: dict[str, int] = {}
    per_life_records: list[dict] = []

    for k in range(lives):
        agent.learning = True
        agent.attach(body)
        obs = check_obs(body.reset(_life_seed(agent_seed, k)), body)

        probe_active = bool(record_probes and isinstance(body, ButtonWorld))
        beh_active = bool(record_behavior_logs and isinstance(body, ButtonWorld))
        if probe_active or beh_active:
            roles = list(body.roles)
            lamp_of = [int(x) for x in body.lamp_of]
            enabling_lamp = int(body.enabling_lamp)
        if probe_active:
            switch_mastery = {
                str(b): _new_switch_tracker()
                for b, r in enumerate(roles)
                if r == "switch"
            }
            matched_probes: list[dict] = []
            role_natural_visits = {
                r: {
                    "visits": 0,
                    "lp_sum": 0.0,
                    "lp_pos_steps": 0,
                    "decisions_changed": 0,
                    "late_visits": 0,
                    "late_lp_sum": 0.0,
                }
                for r in ("switch", "feeder", "noise", "nothing")
            }
        if beh_active:
            first_visit_step_per_button: list[int | None] = [None] * body.n_actions
            step_all_buttons_tried: int | None = None
            steps_feeder_available = 0
            steps_feeder_available_and_hungry = 0
            feeder_visits_total = 0
            feeder_visits_when_available = 0
            feeder_visits_when_unavailable = 0
            feeder_visits_when_available_and_hungry = 0
            feeder_available_at_zero_hunger_visits = 0
            meals_earned = 0
            meals_earned_when_available = 0

        steps = 0
        felt_sum = 0.0
        meals = 0
        err_sum = 0.0
        err_n = 0
        lp_sum = 0.0
        lp_pos_steps = 0
        lp_steps: list[float] = []
        actions_list: list[int] = []
        decisions_changed = 0
        visits_per_button = [0] * body.n_actions
        life_signal_keys: set[tuple[int, int]] = set()
        final_needs = np.asarray(obs.needs, dtype=np.float64)
        reached_done = False

        while max_steps is None or steps < max_steps:
            rng_state = copy.deepcopy(agent.rng.bit_generator.state)
            a = agent.act(obs)
            if record_actions:
                actions_list.append(int(a))

            bundle = agent._bundles[agent._attached_id]
            adapter = bundle.adapter
            shadow_rng = np.random.default_rng()
            shadow_rng.bit_generator.state = rng_state
            shadow_a, _ = plan(
                agent.z,
                adapter.n_actions,
                adapter.act_emb,
                _ModelView(bundle.model, bundle.head),
                bundle.value,
                np.asarray(obs.needs, dtype=np.float64),
                _zero_lp_bonus,
                agent.cfg,
                shadow_rng,
            )
            flipped_here = int(shadow_a) != a
            if flipped_here:
                decisions_changed += 1

            step_1based = steps + 1
            if probe_active and (step_1based == 1 or step_1based % 100 == 0):
                heads_copy = copy.deepcopy(bundle.heads)
                z_copy = agent.z.copy()
                act_emb_copy = adapter.act_emb.copy()
                obs_senses = np.asarray(obs.senses, dtype=np.float64).copy()
                obs_needs = np.asarray(obs.needs, dtype=np.float64).copy()
                enabling_lamp_on = bool(obs_senses[enabling_lamp] == 1.0)
                n_s = body.n_senses
                btn_rows = []
                for b in range(body.n_actions):
                    body_copy = copy.deepcopy(body)
                    obs_b = body_copy.step(b)
                    senses_b = np.asarray(obs_b.senses, dtype=np.float64)
                    dneeds_b = np.asarray(obs_b.needs, dtype=np.float64) - obs_needs
                    target_b = np.concatenate([senses_b, dneeds_b])
                    out_a = heads_copy.action.forward(z_copy, act_emb_copy[b])
                    out_b = heads_copy.blind.forward(z_copy)
                    diff_a = out_a - target_b
                    diff_b = out_b - target_b
                    e_a = float(np.dot(diff_a, diff_a)) / diff_a.size
                    e_b = float(np.dot(diff_b, diff_b)) / diff_b.size
                    diff_al = out_a[:n_s] - senses_b
                    diff_bl = out_b[:n_s] - senses_b
                    e_al = float(np.dot(diff_al, diff_al)) / n_s
                    e_bl = float(np.dot(diff_bl, diff_bl)) / n_s
                    lamp_diff = np.abs(senses_b - obs_senses) > 0.5
                    btn_rows.append(
                        {
                            "button": b,
                            "role": roles[b],
                            "e_action": e_a,
                            "e_blind": e_b,
                            "e_action_lamps": e_al,
                            "e_blind_lamps": e_bl,
                            "explained_full": explained(e_a, e_b),
                            "explained_lamps": explained(e_al, e_bl),
                            "n_lamps_flipped": int(np.sum(lamp_diff)),
                            "flipped_lamps": [int(idx) for idx in np.where(lamp_diff)[0]],
                        }
                    )
                matched_probes.append(
                    {
                        "step": step_1based,
                        "enabling_lamp_on": enabling_lamp_on,
                        "buttons": btn_rows,
                    }
                )

            obs2 = check_obs(body.step(a), body)

            if probe_active:
                pre_lp_bonus = (
                    float(bundle.lp.bonus(agent.region, a)) if agent.region is not None else 0.0
                )
                if roles[a] == "switch":
                    pred_a = _predict_action_head_pure(
                        bundle.heads.action, agent.z, adapter.act_emb[a]
                    )
                    diff_l = pred_a[: body.n_senses] - np.asarray(obs2.senses, dtype=np.float64)
                    pre_e_lamps = float(np.dot(diff_l, diff_l)) / body.n_senses

            agent.learn(obs, a, obs2)

            lp_sig = float(agent.last_lp_sig)
            err_m = float(agent.last_err_m)
            region = agent.region

            steps += 1
            global_step += 1
            visits_per_button[a] += 1
            total_visits_per_button[a] += 1
            lp_sum += lp_sig
            lp_steps.append(lp_sig)
            err_sum += err_m
            err_n += 1

            if probe_active:
                role_a = roles[a]
                if role_a == "switch":
                    tr = switch_mastery[str(a)]
                    tr["visits"] += 1
                    _update_switch_tracker(tr, tr["visits"], pre_e_lamps, lp_sig, pre_lp_bonus)
                rv = role_natural_visits[role_a]
                rv["visits"] += 1
                rv["lp_sum"] += lp_sig
                if lp_sig > 0.0:
                    rv["lp_pos_steps"] += 1
                if flipped_here:
                    rv["decisions_changed"] += 1
                if step_1based >= 1000:
                    rv["late_visits"] += 1
                    rv["late_lp_sum"] += lp_sig

            if region is not None:
                key = (region, a)
                key_visits[key] = key_visits.get(key, 0) + 1
                if lp_sig > 0.0:
                    lp_pos_steps += 1
                    life_signal_keys.add(key)
                    signal_keys.add(key)
                    key_str = f"{region},{a}"
                    if key_str not in first_signal_step_per_key:
                        first_signal_step_per_key[key_str] = global_step
                        first_signal_visit_per_key[key_str] = key_visits[key]

            needs_before = np.asarray(obs.needs, dtype=np.float64)
            needs_after = np.asarray(obs2.needs, dtype=np.float64)
            felt_sum += felt(needs_after)
            if np.any(needs_after < needs_before - 1e-12):
                meals += 1

            if beh_active:
                if first_visit_step_per_button[a] is None:
                    first_visit_step_per_button[a] = steps
                    if step_all_buttons_tried is None and all(
                        v is not None for v in first_visit_step_per_button
                    ):
                        step_all_buttons_tried = steps
                feeder_available = bool(
                    np.asarray(obs.senses, dtype=np.float64)[enabling_lamp] == 1.0
                )
                is_hungry = bool(np.any(needs_before > 1e-12))
                if feeder_available:
                    steps_feeder_available += 1
                    if is_hungry:
                        steps_feeder_available_and_hungry += 1
                if roles[a] == "feeder":
                    feeder_visits_total += 1
                    if feeder_available:
                        feeder_visits_when_available += 1
                        if is_hungry:
                            feeder_visits_when_available_and_hungry += 1
                        else:
                            feeder_available_at_zero_hunger_visits += 1
                    else:
                        feeder_visits_when_unavailable += 1
                if np.any(needs_after < needs_before - 1e-12):
                    meals_earned += 1
                    if feeder_available:
                        meals_earned_when_available += 1

            final_needs = needs_after
            reached_done = bool(obs2.done)
            obs = obs2

            if obs2.done:
                break

        survived = bool(
            steps > 0 and reached_done and float(np.max(final_needs)) < 1.0 - 1e-9
        )
        felt_mean = float(felt_sum / steps) if steps > 0 else 0.0
        model_err = float(err_sum / err_n) if err_n > 0 else None
        lp_mean = float(lp_sum / steps) if steps > 0 else 0.0
        lp_pos_frac = float(lp_pos_steps / steps) if steps > 0 else 0.0
        decisions_changed_frac = float(decisions_changed / steps) if steps > 0 else 0.0
        lp_quarters = (
            [float(np.mean(q)) for q in np.array_split(lp_steps, 4)] if steps >= 4 else []
        )

        bundle = agent._bundles[agent._attached_id]
        life_rec = {
            "steps": steps,
            "survived": survived,
            "felt_mean": felt_mean,
            "meals": meals,
            "model_err": model_err,
            "lp_sum": float(lp_sum),
            "lp_mean": lp_mean,
            "lp_pos_steps": lp_pos_steps,
            "lp_pos_frac": lp_pos_frac,
            "lp_quarters": lp_quarters,
            "decisions_changed": decisions_changed,
            "decisions_changed_frac": decisions_changed_frac,
            "visits_per_button": visits_per_button,
            "buttons_tried": sum(1 for v in visits_per_button if v > 0),
            "distinct_signal_keys": len(life_signal_keys),
            "max_felt": float(bundle.lp.max_felt),
        }
        if record_actions:
            life_rec["actions"] = actions_list
        if probe_active or beh_active:
            life_rec["roles"] = roles
            life_rec["lamp_of"] = lamp_of
            life_rec["enabling_lamp"] = enabling_lamp
        if probe_active:
            life_rec["switch_mastery"] = switch_mastery
            life_rec["matched_probes"] = matched_probes
            life_rec["role_natural_visits"] = role_natural_visits
        if beh_active:
            life_rec["first_visit_step_per_button"] = first_visit_step_per_button
            life_rec["step_all_buttons_tried"] = step_all_buttons_tried
            life_rec["feeder_log"] = {
                "steps_feeder_available": steps_feeder_available,
                "steps_feeder_available_and_hungry": steps_feeder_available_and_hungry,
                "feeder_visits_total": feeder_visits_total,
                "feeder_visits_when_available": feeder_visits_when_available,
                "feeder_visits_when_unavailable": feeder_visits_when_unavailable,
                "feeder_visits_when_available_and_hungry": feeder_visits_when_available_and_hungry,
                "feeder_available_at_zero_hunger_visits": feeder_available_at_zero_hunger_visits,
                "meals_earned": meals_earned,
                "meals_earned_when_available": meals_earned_when_available,
            }
        per_life_records.append(life_rec)

    total_steps = sum(r["steps"] for r in per_life_records)
    total_lp_sum = float(sum(r["lp_sum"] for r in per_life_records))
    total_lp_pos_steps = sum(r["lp_pos_steps"] for r in per_life_records)
    total_decisions_changed = sum(r["decisions_changed"] for r in per_life_records)
    max_felt_end = (
        float(agent._bundles[agent._attached_id].lp.max_felt)
        if agent._attached_id is not None
        else 0.0
    )

    return {
        "lives": per_life_records,
        "total_steps": total_steps,
        "lp_sum": total_lp_sum,
        "lp_per_life": [r["lp_sum"] for r in per_life_records],
        "lp_mean_per_life": [r["lp_mean"] for r in per_life_records],
        "lp_pos_steps": total_lp_pos_steps,
        "lp_pos_frac": float(total_lp_pos_steps / total_steps) if total_steps > 0 else 0.0,
        "distinct_signal_keys": len(signal_keys),
        "visits_per_button": total_visits_per_button,
        "buttons_tried": sum(1 for v in total_visits_per_button if v > 0),
        "first_signal_step_per_key": first_signal_step_per_key,
        "first_signal_visit_per_key": first_signal_visit_per_key,
        "decisions_changed": total_decisions_changed,
        "decisions_changed_frac": (
            float(total_decisions_changed / total_steps) if total_steps > 0 else 0.0
        ),
        "max_felt": max_felt_end,
        "mean_felt": float(np.mean([r["felt_mean"] for r in per_life_records]))
        if per_life_records
        else 0.0,
        "mean_meals": float(np.mean([r["meals"] for r in per_life_records]))
        if per_life_records
        else 0.0,
        "survival_rate": float(np.mean([float(r["survived"]) for r in per_life_records]))
        if per_life_records
        else 0.0,
    }


def _summarize_curiosity_arm(per_seed: dict[int, dict], seeds: list[int], n_actions: int) -> dict:
    if not seeds:
        return {
            "mean_lp_sum": 0.0,
            "mean_lp_pos_frac": 0.0,
            "mean_distinct_signal_keys": 0.0,
            "mean_decisions_changed": 0.0,
            "mean_decisions_changed_frac": 0.0,
            "all_buttons_tried_share": 0.0,
            "mean_meals": 0.0,
            "mean_felt": 0.0,
            "mean_survival_rate": 0.0,
        }

    entries = [per_seed[s] for s in seeds]
    return {
        "mean_lp_sum": float(np.mean([e["lp_sum"] for e in entries])),
        "mean_lp_pos_frac": float(np.mean([e["lp_pos_frac"] for e in entries])),
        "mean_distinct_signal_keys": float(np.mean([e["distinct_signal_keys"] for e in entries])),
        "mean_decisions_changed": float(np.mean([e["decisions_changed"] for e in entries])),
        "mean_decisions_changed_frac": float(
            np.mean([e["decisions_changed_frac"] for e in entries])
        ),
        "all_buttons_tried_share": float(
            np.mean([float(e["buttons_tried"] == n_actions) for e in entries])
        ),
        "mean_meals": float(np.mean([e["mean_meals"] for e in entries])),
        "mean_felt": float(np.mean([e["mean_felt"] for e in entries])),
        "mean_survival_rate": float(np.mean([e["survival_rate"] for e in entries])),
    }


def check_curiosity(
    seeds,
    lives: int,
    max_steps: int | None = None,
    out: Any = None,
    *,
    record_probes: bool = False,
    record_behavior_logs: bool = False,
) -> dict:
    """REAL vs SHAM curiosity check harness (plan v1.1, Task 4; design
    section 14 item 5). Per seed, a fresh `Agent` lives `lives` lives in
    one plain `ButtonWorld` (REAL) and another fresh `Agent` (same seed)
    in one `sham_body`-wrapped `ButtonWorld` (SHAM), with the same land
    seeds (`_life_seed`). Writes JSON to `out` if given.
    """

    seeds = list(seeds)
    per_seed_real: dict[int, dict] = {}
    per_seed_sham: dict[int, dict] = {}
    n_actions = ButtonWorld().n_actions

    for s in seeds:
        agent_real = Agent(Config(), np.random.default_rng(s))
        body_real = ButtonWorld()
        per_seed_real[s] = _run_curiosity_arm(
            agent_real,
            body_real,
            s,
            lives,
            max_steps,
            record_probes=record_probes,
            record_behavior_logs=record_behavior_logs,
        )

        agent_sham = Agent(Config(), np.random.default_rng(s))
        inner_sham = ButtonWorld()
        body_sham = sham_body(inner_sham, np.random.default_rng([s, _SHAM_TAG]))
        per_seed_sham[s] = _run_curiosity_arm(
            agent_sham,
            body_sham,
            s,
            lives,
            max_steps,
            record_probes=record_probes,
            record_behavior_logs=record_behavior_logs,
        )

    result = {
        "seeds": seeds,
        "lives": lives,
        "max_steps": max_steps,
        "real": {
            "per_seed": {str(s): per_seed_real[s] for s in seeds},
            "summary": _summarize_curiosity_arm(per_seed_real, seeds, n_actions),
        },
        "sham": {
            "per_seed": {str(s): per_seed_sham[s] for s in seeds},
            "summary": _summarize_curiosity_arm(per_seed_sham, seeds, n_actions),
        },
    }
    return _write_out(result, out)


def _zero_lp_observe(region: int, a: int, e_action: float, e_blind: float) -> float:
    return 0.0


def _zero_lp_bonus_2arg(region: int, a: int) -> float:
    return 0.0


def check_curiosity_zeroed(
    seeds,
    lives: int,
    max_steps: int | None = None,
    out: Any = None,
    *,
    record_behavior_logs: bool = False,
) -> dict:
    """Part B behavioral control arm: plain `ButtonWorld` with the same
    agent/land seeds as `check_curiosity`'s REAL arm, but with `lp.observe`
    and `lp.bonus` returning 0.0 (no change to `Agent` or `Config`).
    """

    seeds = list(seeds)
    per_seed_zeroed: dict[int, dict] = {}
    n_actions = ButtonWorld().n_actions

    for s in seeds:
        agent = Agent(Config(), np.random.default_rng(s))
        body = ButtonWorld()
        agent.attach(body)
        bundle = agent._bundles[agent._attached_id]
        bundle.lp.observe = _zero_lp_observe
        bundle.lp.bonus = _zero_lp_bonus_2arg
        per_seed_zeroed[s] = _run_curiosity_arm(
            agent,
            body,
            s,
            lives,
            max_steps,
            record_probes=False,
            record_behavior_logs=record_behavior_logs,
        )

    result = {
        "seeds": seeds,
        "lives": lives,
        "max_steps": max_steps,
        "real_zeroed": {
            "per_seed": {str(s): per_seed_zeroed[s] for s in seeds},
            "summary": _summarize_curiosity_arm(per_seed_zeroed, seeds, n_actions),
        },
    }
    return _write_out(result, out)
