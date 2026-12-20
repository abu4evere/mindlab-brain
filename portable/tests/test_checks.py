"""Tests for the portability checks and the settings pilot harness
(portable/checks.py, plan v1 Task 11; controller ruling R22 for the exact
wrapper behaviour, the check/report shapes and the life-seed scheme).

Mind Lab rule (R22): this task builds the harness only. These tests use
tiny sizes (a few lives of a few hundred steps, here far smaller still) as
smoke tests -- no study or pilot data is produced or kept; nothing under
`portable/output/` is committed.

The plan's two named tests:
- `test_scramble_wrapper_is_permutation` -- the scrambled body's obs is a
  fixed permutation of the plain body's under the matching permuted
  actions.
- `test_noise_sense_is_independent` -- the noise sense's values do not
  depend on actions (or on the inner body at all).

Plus, per ruling R22's "Tests":
- `test_scramble_permutation_changes_between_resets`
- `test_noise_body_sizes_and_contract`
- `test_checks_smoke` -- `check_scramble`, `check_noise` and `pilot` at
  tiny sizes (2 seeds, 2 lives, max_steps 50): finite, JSON serialisable,
  and `pilot`'s ranking is a permutation of the grid.
- `test_pilot_rejects_unknown_setting_key`

Plus, final-review fixes:
- finding I1 -- `test_check_noise_lp_share_handles_nonpositive_plain`,
  `test_check_noise_lp_share_mean_none_when_all_seeds_nonpositive`:
  `_run_lives` monkeypatched so a seed's plain-arm `lp_mean` is exactly
  0 (or every seed's is), checking `lp_share_noise` reports `None`
  rather than a vacuous 0 or an exploded ratio, and that
  `plain_lp_positive` says so.
- before-freeze minor 5a -- `test_pilot_requires_lives_keyword`: `pilot`
  with no `lives` given raises (a required keyword argument now, no
  default).
- before-freeze minor 5b -- `test_mean_across_seeds_raises_on_mismatched_block_counts`,
  `test_mean_across_seeds_matches_when_equal`: `_mean_across_seeds` on
  seeds with differing block counts.

All tests keep `max_steps` small (<= 50) and `lives` small (<= 2) to stay
well under the ~60s file budget (ruling R22).
"""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

import portable.checks as checks_mod
from portable.body import check_obs
from portable.checks import (
    _mean_across_seeds,
    check_noise,
    check_scramble,
    noise_body,
    pilot,
    scramble_body,
)
from portable.worlds.buttons import ButtonWorld


def _all_finite(obj) -> bool:
    """True if every number reachable inside `obj` (a JSON-ready nest of
    dicts/lists/str/int/float) is finite. Used to check a check/pilot
    report has no nan/inf leaking out of it.
    """

    if isinstance(obj, dict):
        return all(_all_finite(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return all(_all_finite(v) for v in obj)
    if isinstance(obj, bool):
        return True
    if isinstance(obj, (int, float)):
        return math.isfinite(obj)
    return True


def test_scramble_wrapper_is_permutation():
    """The scrambled body's obs is a fixed permutation of the plain
    body's under the matching permuted actions: driving a second, plain
    instance of the same world (same seed) with `perm_a[a]` instead of
    `a` must give senses that equal the scrambled body's own senses with
    `perm_s` undone.
    """

    inner_plain = ButtonWorld(n_buttons=5, n_lamps=6, life=200)
    inner_wrapped = ButtonWorld(n_buttons=5, n_lamps=6, life=200)
    wrapper_rng = np.random.default_rng(123)
    scrambled = scramble_body(inner_wrapped, wrapper_rng)

    obs_plain = inner_plain.reset(7)
    obs_scr = scrambled.reset(7)

    perm_s = scrambled.perm_s
    perm_a = scrambled.perm_a

    assert np.array_equal(obs_scr.senses, obs_plain.senses[perm_s])
    assert np.array_equal(obs_scr.needs, obs_plain.needs)
    assert obs_scr.done == obs_plain.done

    action_rng = np.random.default_rng(0)
    for _ in range(30):
        a_ext = int(action_rng.integers(5))
        obs_plain = inner_plain.step(int(perm_a[a_ext]))
        obs_scr = scrambled.step(a_ext)

        assert np.array_equal(obs_scr.senses, obs_plain.senses[perm_s])
        assert np.array_equal(obs_scr.needs, obs_plain.needs)
        assert obs_scr.done == obs_plain.done

        if obs_plain.done:
            break


def test_scramble_permutation_changes_between_resets():
    inner = ButtonWorld(n_buttons=6, n_lamps=6, life=50)
    scrambled = scramble_body(inner, np.random.default_rng(10))

    scrambled.reset(0)
    first_a = scrambled.perm_a.copy()
    first_s = scrambled.perm_s.copy()

    changed = False
    for seed in range(1, 10):
        scrambled.reset(seed)
        if not np.array_equal(scrambled.perm_a, first_a) or not np.array_equal(
            scrambled.perm_s, first_s
        ):
            changed = True
            break

    assert changed, "the scramble wrapper's permutation never changed across 9 resets"


def test_noise_sense_is_independent():
    """The extra sense's values must depend only on the wrapper's own
    rng, never on the actions taken or on the inner body's own seed/state:
    two wrappers sharing a wrapper rng seed, but driving differently
    seeded inner bodies with different action sequences, see the same
    noise-sense values step for step.
    """

    inner1 = ButtonWorld(n_buttons=5, n_lamps=6, life=50)
    inner2 = ButtonWorld(n_buttons=5, n_lamps=6, life=50)
    noisy1 = noise_body(inner1, np.random.default_rng(55))
    noisy2 = noise_body(inner2, np.random.default_rng(55))

    obs1 = noisy1.reset(1)
    obs2 = noisy2.reset(999)
    assert obs1.senses[-1] == obs2.senses[-1]

    for a in range(5):
        step1 = noisy1.step(a)
        step2 = noisy2.step((a + 2) % 5)
        assert step1.senses[-1] == step2.senses[-1]


def test_noise_body_sizes_and_contract():
    inner = ButtonWorld(n_buttons=5, n_lamps=6, life=50)
    nb = noise_body(inner, np.random.default_rng(3))

    assert nb.n_senses == inner.n_senses + 1
    assert nb.n_needs == inner.n_needs
    assert nb.n_actions == inner.n_actions

    obs = check_obs(nb.reset(0), nb)
    for _ in range(10):
        obs = check_obs(nb.step(0), nb)
        if obs.done:
            obs = check_obs(nb.reset(1), nb)


def test_checks_smoke():
    """`check_scramble`, `check_noise` and `pilot` at tiny sizes (2 seeds,
    2 lives, max_steps 50): every number finite, the whole report JSON
    serialisable, and `pilot`'s ranking a permutation of the grid it was
    given.
    """

    seeds = (1, 2)
    lives = 2
    max_steps = 50

    scramble_report = check_scramble(seeds, lives, max_steps=max_steps)
    assert _all_finite(scramble_report)
    json.dumps(scramble_report)
    assert scramble_report["plain"]["mean_by_block"]
    assert scramble_report["scrambled"]["mean_by_block"]

    noise_report = check_noise(seeds, lives, max_steps=max_steps)
    assert _all_finite(noise_report)
    json.dumps(noise_report)
    assert "lp_share_noise" in noise_report
    assert "mean" in noise_report["lp_share_noise"]

    settings_grid = [{}, {"lr": 2e-3}, {"gamma": 0.9}]
    pilot_report = pilot(settings_grid, seeds=seeds, lives=lives, max_steps=max_steps)
    assert _all_finite(pilot_report)
    json.dumps(pilot_report)

    ranking = pilot_report["ranking"]
    assert len(ranking) == len(settings_grid)
    ranked_settings = [entry["setting"] for entry in ranking]
    for setting in settings_grid:
        assert setting in ranked_settings
    for entry in ranking:
        assert entry["setting"] in settings_grid
    scores = [entry["mean_score"] for entry in ranking]
    assert scores == sorted(scores, reverse=True)


def test_check_scramble_writes_out(tmp_path):
    out = tmp_path / "subdir" / "scramble.json"
    result = check_scramble((1,), 2, max_steps=20, out=out)
    assert out.exists()
    on_disk = json.loads(out.read_text())
    assert on_disk == result


def test_pilot_rejects_unknown_setting_key():
    with pytest.raises(ValueError):
        pilot([{"not_a_real_field": 1}], seeds=(1,), lives=1, max_steps=10)


# ----------------------------------------------------------------------
# finding I1: the noise gate's lp_share_noise
# ----------------------------------------------------------------------


def test_check_noise_lp_share_handles_nonpositive_plain(monkeypatch):
    """A seed whose plain-arm `lp_mean` is exactly 0 must get
    `lp_share_noise["per_seed"]` = `None` for that seed (not the old
    formula's vacuous 0), while a seed with a positive plain-arm
    `lp_mean` still gets the ordinary ratio. `_run_lives` is monkeypatched
    so the plain/noise `lp_mean` values are exact, known numbers rather
    than whatever a few real lives happen to produce.
    """

    plain_lp = {1: 0.0, 2: 0.5}
    noise_lp = {1: 0.3, 2: 0.6}

    def fake_run_lives(agent, body, agent_seed, lives, max_steps):
        lp = plain_lp[agent_seed] if isinstance(body, ButtonWorld) else noise_lp[agent_seed]
        return [{"meals": 0, "lp_mean": lp} for _ in range(lives)]

    monkeypatch.setattr(checks_mod, "_run_lives", fake_run_lives)

    result = check_noise((1, 2), lives=4, max_steps=10)
    json.dumps(result)  # None must survive JSON round-tripping as null

    share = result["lp_share_noise"]
    assert share["per_seed"]["1"] is None
    assert share["per_seed"]["2"] == pytest.approx((0.6 - 0.5) / 0.5)
    assert share["mean"] == pytest.approx((0.6 - 0.5) / 0.5)
    assert share["plain_lp_positive"]["per_seed"]["1"] is False
    assert share["plain_lp_positive"]["per_seed"]["2"] is True
    assert share["plain_lp_positive"]["all"] is False


def test_check_noise_lp_share_mean_none_when_all_seeds_nonpositive(monkeypatch):
    """When every seed's plain-arm `lp_mean` is non-positive, there is no
    seed left to average, so `lp_share_noise["mean"]` must be `None` too
    (not `nan`, not a crash from `np.mean([])`).
    """

    plain_lp = {1: 0.0, 2: -0.1}
    noise_lp = {1: 0.1, 2: 0.2}

    def fake_run_lives(agent, body, agent_seed, lives, max_steps):
        lp = plain_lp[agent_seed] if isinstance(body, ButtonWorld) else noise_lp[agent_seed]
        return [{"meals": 0, "lp_mean": lp} for _ in range(lives)]

    monkeypatch.setattr(checks_mod, "_run_lives", fake_run_lives)

    result = check_noise((1, 2), lives=3, max_steps=10)
    json.dumps(result)

    share = result["lp_share_noise"]
    assert share["per_seed"]["1"] is None
    assert share["per_seed"]["2"] is None
    assert share["mean"] is None
    assert share["plain_lp_positive"]["all"] is False


# ----------------------------------------------------------------------
# before-freeze minor 5a: pilot's `lives` is required
# ----------------------------------------------------------------------


def test_pilot_requires_lives_keyword():
    with pytest.raises(TypeError):
        pilot([{}], seeds=(1,), max_steps=10)  # no `lives` at all


def test_pilot_rejects_lives_as_positional():
    with pytest.raises(TypeError):
        pilot([{}], (1,), 2, 10)  # seeds/lives/max_steps are keyword-only now


# ----------------------------------------------------------------------
# before-freeze minor 5b: _mean_across_seeds' equal-block-count assertion
# ----------------------------------------------------------------------


def test_mean_across_seeds_matches_when_equal():
    per_seed_blocks = {1: [1.0, 2.0], 2: [3.0, 4.0]}
    result = _mean_across_seeds(per_seed_blocks, (1, 2))
    assert result == [2.0, 3.0]


def test_mean_across_seeds_raises_on_mismatched_block_counts():
    per_seed_blocks = {1: [1.0, 2.0], 2: [1.0]}
    with pytest.raises(ValueError):
        _mean_across_seeds(per_seed_blocks, (1, 2))
