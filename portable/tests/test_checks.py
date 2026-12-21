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
from portable.agent import Agent
from portable.body import check_obs
from portable.checks import (
    _SHAM_TAG,
    _life_seed,
    _mean_across_seeds,
    _run_curiosity_arm,
    _zero_lp_bonus_2arg,
    _zero_lp_observe,
    check_curiosity,
    check_curiosity_zeroed,
    check_noise,
    check_scramble,
    noise_body,
    pilot,
    scramble_body,
    sham_body,
)
from portable.config import Config
from portable.core.progress import LearningProgress
from portable.run import run_life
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


# ----------------------------------------------------------------------
# Portable-brain v1.1, Task 4: sham_body and check_curiosity
# ----------------------------------------------------------------------


def test_sham_ignores_action():
    """Two sham wrappers with the same wrapper rng seed and the same land
    seed must produce identical observation streams under completely
    different action sequences; a different wrapper seed diverges."""

    inner1 = ButtonWorld(n_buttons=5, n_lamps=6, life=100)
    inner2 = ButtonWorld(n_buttons=5, n_lamps=6, life=100)
    inner3 = ButtonWorld(n_buttons=5, n_lamps=6, life=100)

    sham1 = sham_body(inner1, np.random.default_rng(55))
    sham2 = sham_body(inner2, np.random.default_rng(55))
    sham3 = sham_body(inner3, np.random.default_rng(56))

    obs1 = sham1.reset(7)
    obs2 = sham2.reset(7)
    obs3 = sham3.reset(7)
    assert np.array_equal(obs1.senses, obs2.senses)
    assert np.array_equal(obs1.needs, obs2.needs)
    assert obs1.done == obs2.done

    diverged_from_55 = False
    for i in range(30):
        a1 = i % 5
        a2 = (4 - i) % 5
        obs1 = sham1.step(a1)
        obs2 = sham2.step(a2)
        obs3 = sham3.step(a1)

        assert np.array_equal(obs1.senses, obs2.senses)
        assert np.array_equal(obs1.needs, obs2.needs)
        assert obs1.done == obs2.done

        if not np.array_equal(obs1.senses, obs3.senses) or not np.array_equal(
            obs1.needs, obs3.needs
        ):
            diverged_from_55 = True

        if obs1.done:
            break

    assert diverged_from_55, "different wrapper seeds produced identical sham trajectories"


def test_sham_contract():
    inner = ButtonWorld(n_buttons=5, n_lamps=6, life=50)
    sb = sham_body(inner, np.random.default_rng(11))

    assert sb.n_senses == inner.n_senses
    assert sb.n_needs == inner.n_needs
    assert sb.n_actions == inner.n_actions

    obs = check_obs(sb.reset(0), sb)
    for i in range(10):
        obs = check_obs(sb.step(i % sb.n_actions), sb)
        if obs.done:
            obs = check_obs(sb.reset(1 + i), sb)

    with pytest.raises(ValueError):
        sb.step(-1)
    with pytest.raises(ValueError):
        sb.step(sb.n_actions)


def test_check_curiosity_smoke():
    """`check_curiosity` at tiny sizes (2 seeds, 1 life, max_steps 100):
    finite, JSON-serialisable, both arms present with required metrics."""

    report = check_curiosity((1, 2), lives=1, max_steps=100)
    assert _all_finite(report)
    json.dumps(report)

    assert report["seeds"] == [1, 2]
    assert report["lives"] == 1
    assert report["max_steps"] == 100

    for arm in ("real", "sham"):
        assert arm in report
        assert "summary" in report[arm]
        per_seed = report[arm]["per_seed"]
        for s in ("1", "2"):
            assert s in per_seed
            entry = per_seed[s]
            assert len(entry["lives"]) == 1
            assert 0 < entry["total_steps"] <= 100
            assert len(entry["lp_per_life"]) == 1
            assert len(entry["lp_mean_per_life"]) == 1
            assert entry["lp_pos_steps"] >= 0
            assert 0.0 <= entry["lp_pos_frac"] <= 1.0
            assert entry["distinct_signal_keys"] >= 0
            assert len(entry["visits_per_button"]) == 5
            assert sum(entry["visits_per_button"]) == entry["total_steps"]
            assert entry["buttons_tried"] == sum(
                1 for v in entry["visits_per_button"] if v > 0
            )
            assert isinstance(entry["first_signal_step_per_key"], dict)
            assert isinstance(entry["first_signal_visit_per_key"], dict)
            assert entry["decisions_changed"] >= 0
            assert 0.0 <= entry["decisions_changed_frac"] <= 1.0
            assert entry["max_felt"] >= 0.0
            assert "lp_sum" in entry
            assert "mean_felt" in entry
            assert "mean_meals" in entry
            assert 0.0 <= entry["survival_rate"] <= 1.0


def test_check_curiosity_shadow_replan_no_side_effects():
    """The shadow re-plan must not mutate `agent.rng` or any agent state:
    `check_curiosity`'s REAL arm must match a direct `run_life` call on
    the same seed and land seed."""

    report = check_curiosity((3,), lives=1, max_steps=60)
    life = report["real"]["per_seed"]["3"]["lives"][0]

    agent = Agent(Config(), np.random.default_rng(3))
    body = ButtonWorld()
    ref = run_life(agent, body, seed=_life_seed(3, 0), learn=True, max_steps=60)

    assert life["steps"] == ref["steps"]
    assert life["survived"] == ref["survived"]
    assert life["meals"] == ref["meals"]
    assert life["felt_mean"] == pytest.approx(ref["felt_mean"])
    assert life["model_err"] == pytest.approx(ref["model_err"])
    assert life["lp_mean"] == pytest.approx(ref["lp_mean"])


def test_check_curiosity_zero_bonus_changes_zero_decisions(monkeypatch):
    """When `LearningProgress.bonus` is identically zero, the shadow
    re-plan with zero bonus must agree with `act()` on every step
    (including tie-breaks, proving the RNG state is cloned cleanly)."""

    monkeypatch.setattr(LearningProgress, "bonus", lambda self, region, a: 0.0)
    report = check_curiosity((4,), lives=1, max_steps=60)

    assert report["real"]["per_seed"]["4"]["decisions_changed"] == 0
    assert report["sham"]["per_seed"]["4"]["decisions_changed"] == 0


def test_check_curiosity_writes_out(tmp_path):
    out = tmp_path / "subdir" / "curiosity.json"
    result = check_curiosity((1,), 1, max_steps=20, out=out)
    assert out.exists()
    on_disk = json.loads(out.read_text())
    assert on_disk == result


def _assert_bit_equal_state(label: str, a, b) -> None:
    if isinstance(a, np.ndarray):
        assert isinstance(b, np.ndarray), f"{label}: type mismatch {type(a)} vs {type(b)}"
        assert np.array_equal(a, b), f"{label}: array values differ"
    elif isinstance(a, dict):
        assert isinstance(b, dict) and set(a.keys()) == set(b.keys()), f"{label}: dict keys differ"
        for k in a:
            _assert_bit_equal_state(f"{label}[{k!r}]", a[k], b[k])
    elif isinstance(a, (list, tuple)):
        assert isinstance(b, (list, tuple)) and len(a) == len(b), f"{label}: seq len differs"
        for i, (xa, xb) in enumerate(zip(a, b)):
            _assert_bit_equal_state(f"{label}[{i}]", xa, xb)
    elif isinstance(a, float):
        if math.isnan(a) and math.isnan(b):
            return
        assert a == b, f"{label}: {a!r} != {b!r}"
    else:
        assert a == b, f"{label}: {a!r} != {b!r}"


def _assert_opt_equal(label: str, opt_a, opt_b) -> None:
    if opt_a is None or opt_b is None:
        assert opt_a is opt_b, f"{label}: one optimizer is None"
        return
    assert opt_a.t == opt_b.t, f"{label}.t: {opt_a.t} != {opt_b.t}"
    _assert_bit_equal_state(f"{label}._m", opt_a._m, opt_b._m)
    _assert_bit_equal_state(f"{label}._v", opt_a._v, opt_b._v)


def test_matched_probes_zero_side_effects():
    """With probes on vs off, the same seeds must produce bit-for-bit
    identical actions, metrics, RNG state, weights, optimizer states, and
    LearningProgress values in both REAL and SHAM."""

    metric_keys = (
        "steps",
        "survived",
        "felt_mean",
        "meals",
        "model_err",
        "lp_sum",
        "lp_mean",
        "lp_pos_steps",
        "lp_pos_frac",
        "lp_quarters",
        "decisions_changed",
        "decisions_changed_frac",
        "visits_per_button",
        "buttons_tried",
        "distinct_signal_keys",
        "max_felt",
        "actions",
    )

    for seed in (1, 2):
        for arm in ("real", "sham"):
            agent_off = Agent(Config(), np.random.default_rng(seed))
            agent_on = Agent(Config(), np.random.default_rng(seed))
            if arm == "real":
                body_off = ButtonWorld()
                body_on = ButtonWorld()
            else:
                body_off = sham_body(ButtonWorld(), np.random.default_rng([seed, _SHAM_TAG]))
                body_on = sham_body(ButtonWorld(), np.random.default_rng([seed, _SHAM_TAG]))

            res_off = _run_curiosity_arm(
                agent_off, body_off, seed, lives=2, max_steps=250, record_probes=False, record_actions=True
            )
            res_on = _run_curiosity_arm(
                agent_on, body_on, seed, lives=2, max_steps=250, record_probes=True, record_actions=True
            )

            for k, (l_off, l_on) in enumerate(zip(res_off["lives"], res_on["lives"])):
                for mk in metric_keys:
                    _assert_bit_equal_state(f"seed={seed} {arm} life={k} {mk}", l_off[mk], l_on[mk])

            if arm == "real":
                total_steps = sum(l["steps"] for l in res_on["lives"])
                total_lp = sum(l["lp_sum"] for l in res_on["lives"])
                nat_steps = sum(
                    rv["visits"]
                    for l in res_on["lives"]
                    for rv in l["role_natural_visits"].values()
                )
                nat_lp = sum(
                    rv["lp_sum"]
                    for l in res_on["lives"]
                    for rv in l["role_natural_visits"].values()
                )
                assert nat_steps == total_steps
                assert nat_lp == pytest.approx(total_lp)
                for l in res_on["lives"]:
                    if l["steps"] >= 100:
                        probe_steps = [p["step"] for p in l["matched_probes"]]
                        assert 1 in probe_steps and 100 in probe_steps

            _assert_bit_equal_state(
                f"seed={seed} {arm} rng",
                agent_off.rng.bit_generator.state,
                agent_on.rng.bit_generator.state,
            )
            for attr in ("h", "h_slow", "z", "prev_action", "prev_needs", "region", "last_err_m", "last_lp_sig", "last_z_after"):
                _assert_bit_equal_state(f"seed={seed} {arm} {attr}", getattr(agent_off, attr), getattr(agent_on, attr))

            _assert_bit_equal_state(f"seed={seed} {arm} gru", agent_off.encoder.gru.params, agent_on.encoder.gru.params)
            _assert_bit_equal_state(f"seed={seed} {arm} slow_gru", agent_off.encoder.slow["gru"], agent_on.encoder.slow["gru"])
            _assert_bit_equal_state(f"seed={seed} {arm} model", agent_off.model.params, agent_on.model.params)
            _assert_bit_equal_state(f"seed={seed} {arm} value", agent_off.value.params, agent_on.value.params)
            _assert_opt_equal(f"seed={seed} {arm} enc_opt", agent_off.encoder._opt, agent_on.encoder._opt)
            _assert_opt_equal(f"seed={seed} {arm} model_opt", agent_off.model.opt, agent_on.model.opt)
            _assert_opt_equal(f"seed={seed} {arm} value_opt", agent_off.value.opt, agent_on.value.opt)

            b_off = agent_off._bundles[agent_off._attached_id]
            b_on = agent_on._bundles[agent_on._attached_id]
            _assert_bit_equal_state(f"seed={seed} {arm} adapter", b_off.adapter.params, b_on.adapter.params)
            _assert_bit_equal_state(f"seed={seed} {arm} slow_inp", b_off.adapter.slow_inp, b_on.adapter.slow_inp)
            _assert_bit_equal_state(f"seed={seed} {arm} head", b_off.head.params, b_on.head.params)
            _assert_bit_equal_state(f"seed={seed} {arm} reliability", b_off.head._reliability, b_on.head._reliability)
            _assert_bit_equal_state(f"seed={seed} {arm} heads.action", b_off.heads.action.params, b_on.heads.action.params)
            _assert_bit_equal_state(f"seed={seed} {arm} heads.blind", b_off.heads.blind.params, b_on.heads.blind.params)
            _assert_opt_equal(f"seed={seed} {arm} head_opt", b_off.head.opt, b_on.head.opt)
            _assert_opt_equal(f"seed={seed} {arm} heads_opt_a", b_off.heads._opt_action, b_on.heads._opt_action)
            _assert_opt_equal(f"seed={seed} {arm} heads_opt_b", b_off.heads._opt_blind, b_on.heads._opt_blind)

            lp_off, lp_on = b_off.lp, b_on.lp
            _assert_bit_equal_state(f"seed={seed} {arm} lp.protos", lp_off._protos, lp_on._protos)
            _assert_bit_equal_state(f"seed={seed} {arm} lp.visits", lp_off._visits, lp_on._visits)
            _assert_bit_equal_state(f"seed={seed} {arm} lp.last_signal", lp_off._last_signal, lp_on._last_signal)
            _assert_bit_equal_state(f"seed={seed} {arm} lp.max_felt", lp_off.max_felt, lp_on.max_felt)
            _assert_bit_equal_state(f"seed={seed} {arm} lp.blocks", lp_off._blocks, lp_on._blocks)
            assert set(lp_off._history.keys()) == set(lp_on._history.keys())
            for hk in lp_off._history:
                _assert_bit_equal_state(
                    f"seed={seed} {arm} lp.history[{hk!r}]",
                    list(lp_off._history[hk]),
                    list(lp_on._history[hk]),
                )


def test_real_zeroed_arm_zero_lp():
    """Part B's `check_curiosity_zeroed` must be deterministic and produce
    strictly zero learning progress and zero decision flips."""

    r1 = check_curiosity_zeroed((1,), lives=2, max_steps=120)
    r2 = check_curiosity_zeroed((1,), lives=2, max_steps=120)
    assert _all_finite(r1)
    json.dumps(r1)
    assert r1 == r2

    entry = r1["real_zeroed"]["per_seed"]["1"]
    assert entry["lp_sum"] == 0.0
    assert entry["lp_pos_steps"] == 0
    assert entry["decisions_changed"] == 0
    assert entry["max_felt"] == 0.0
    for life in entry["lives"]:
        assert life["lp_sum"] == 0.0
        assert life["decisions_changed"] == 0
        assert 0 < life["steps"] <= 120


def test_behavior_logs_zero_side_effects():
    """With `record_behavior_logs=True` vs `False`, the same seeds must produce
    bit-for-bit identical actions, metrics, RNG state, weights, optimizer
    states, and LearningProgress values in both REAL and REAL-ZEROED."""

    metric_keys = (
        "steps",
        "survived",
        "felt_mean",
        "meals",
        "model_err",
        "lp_sum",
        "lp_mean",
        "lp_pos_steps",
        "lp_pos_frac",
        "lp_quarters",
        "decisions_changed",
        "decisions_changed_frac",
        "visits_per_button",
        "buttons_tried",
        "distinct_signal_keys",
        "max_felt",
        "actions",
    )

    for seed in (1, 2):
        for arm in ("real", "real_zeroed"):
            agent_off = Agent(Config(), np.random.default_rng(seed))
            agent_on = Agent(Config(), np.random.default_rng(seed))
            body_off = ButtonWorld()
            body_on = ButtonWorld()

            if arm == "real_zeroed":
                for ag, bd in ((agent_off, body_off), (agent_on, body_on)):
                    ag.attach(bd)
                    bundle = ag._bundles[ag._attached_id]
                    bundle.lp.observe = _zero_lp_observe
                    bundle.lp.bonus = _zero_lp_bonus_2arg

            res_off = _run_curiosity_arm(
                agent_off,
                body_off,
                seed,
                lives=2,
                max_steps=250,
                record_actions=True,
                record_behavior_logs=False,
            )
            res_on = _run_curiosity_arm(
                agent_on,
                body_on,
                seed,
                lives=2,
                max_steps=250,
                record_actions=True,
                record_behavior_logs=True,
            )

            assert len(res_off["lives"]) == len(res_on["lives"]) == 2
            for idx, (l_off, l_on) in enumerate(zip(res_off["lives"], res_on["lives"])):
                for k in metric_keys:
                    _assert_bit_equal_state(f"{arm} seed={seed} life={idx} {k}", l_off[k], l_on[k])

                fv = l_on["first_visit_step_per_button"]
                sat = l_on["step_all_buttons_tried"]
                assert len(fv) == 5
                for b, v in enumerate(l_on["visits_per_button"]):
                    if v == 0:
                        assert fv[b] is None
                    else:
                        assert 1 <= fv[b] <= l_on["steps"]
                if l_on["buttons_tried"] == 5:
                    assert sat == max(fv)
                else:
                    assert sat is None

                fl = l_on["feeder_log"]
                assert fl["feeder_visits_total"] == (
                    fl["feeder_visits_when_available"] + fl["feeder_visits_when_unavailable"]
                )
                assert fl["feeder_visits_when_available"] == (
                    fl["feeder_visits_when_available_and_hungry"]
                    + fl["feeder_available_at_zero_hunger_visits"]
                )
                assert fl["meals_earned"] == l_on["meals"]
                assert fl["meals_earned_when_available"] == fl["feeder_visits_when_available_and_hungry"]
                assert fl["steps_feeder_available_and_hungry"] <= fl["steps_feeder_available"] <= l_on["steps"]

            _assert_bit_equal_state(
                f"{arm} seed={seed} rng",
                agent_off.rng.bit_generator.state,
                agent_on.rng.bit_generator.state,
            )
            for attr in ("h", "h_slow", "z", "prev_action", "prev_needs", "region", "last_err_m", "last_lp_sig", "last_z_after"):
                _assert_bit_equal_state(f"{arm} seed={seed} {attr}", getattr(agent_off, attr), getattr(agent_on, attr))

            _assert_bit_equal_state(f"{arm} seed={seed} gru", agent_off.encoder.gru.params, agent_on.encoder.gru.params)
            _assert_bit_equal_state(f"{arm} seed={seed} slow_gru", agent_off.encoder.slow["gru"], agent_on.encoder.slow["gru"])
            _assert_bit_equal_state(f"{arm} seed={seed} model", agent_off.model.params, agent_on.model.params)
            _assert_bit_equal_state(f"{arm} seed={seed} value", agent_off.value.params, agent_on.value.params)
            _assert_opt_equal(f"{arm} seed={seed} enc_opt", agent_off.encoder._opt, agent_on.encoder._opt)
            _assert_opt_equal(f"{arm} seed={seed} model_opt", agent_off.model.opt, agent_on.model.opt)
            _assert_opt_equal(f"{arm} seed={seed} value_opt", agent_off.value.opt, agent_on.value.opt)

            b_off = agent_off._bundles[agent_off._attached_id]
            b_on = agent_on._bundles[agent_on._attached_id]
            _assert_bit_equal_state(f"{arm} seed={seed} adapter", b_off.adapter.params, b_on.adapter.params)
            _assert_bit_equal_state(f"{arm} seed={seed} slow_inp", b_off.adapter.slow_inp, b_on.adapter.slow_inp)
            _assert_bit_equal_state(f"{arm} seed={seed} head", b_off.head.params, b_on.head.params)
            _assert_bit_equal_state(f"{arm} seed={seed} reliability", b_off.head._reliability, b_on.head._reliability)
            _assert_bit_equal_state(f"{arm} seed={seed} heads.action", b_off.heads.action.params, b_on.heads.action.params)
            _assert_bit_equal_state(f"{arm} seed={seed} heads.blind", b_off.heads.blind.params, b_on.heads.blind.params)
            _assert_opt_equal(f"{arm} seed={seed} head_opt", b_off.head.opt, b_on.head.opt)
            _assert_opt_equal(f"{arm} seed={seed} heads_opt_a", b_off.heads._opt_action, b_on.heads._opt_action)
            _assert_opt_equal(f"{arm} seed={seed} heads_opt_b", b_off.heads._opt_blind, b_on.heads._opt_blind)

            lp_off, lp_on = b_off.lp, b_on.lp
            _assert_bit_equal_state(f"{arm} seed={seed} lp.protos", lp_off._protos, lp_on._protos)
            _assert_bit_equal_state(f"{arm} seed={seed} lp.visits", lp_off._visits, lp_on._visits)
            _assert_bit_equal_state(f"{arm} seed={seed} lp.last_signal", lp_off._last_signal, lp_on._last_signal)
            _assert_bit_equal_state(f"{arm} seed={seed} lp.max_felt", lp_off.max_felt, lp_on.max_felt)
            _assert_bit_equal_state(f"{arm} seed={seed} lp.blocks", lp_off._blocks, lp_on._blocks)
            assert set(lp_off._history.keys()) == set(lp_on._history.keys())
            for hk in lp_off._history:
                _assert_bit_equal_state(
                    f"{arm} seed={seed} lp.history[{hk!r}]",
                    list(lp_off._history[hk]),
                    list(lp_on._history[hk]),
                )
