"""The agent that joins every portable-brain piece into one object (plan
v1, Task 10; controller ruling R18, the final word wherever it and the
plan's prose differ; portable-brain v1.1, Task 3, for the curiosity
wiring below -- design `D:/mindlab/design/portable_brain/design.md`
section 14).

One `Agent` persists across every life and every body it is ever
attached to (design v2, section 3.5; global constraint: "the agent has
no reset"). It owns the shared core -- `Encoder`, the action model,
`Value`, and `Replay` -- and keeps one small per-body bundle (`Adapter`,
that body's own `NeedHead`, its own pair of curiosity predictors
(`ProgressHeads`), and its own `LearningProgress`) for every body it has
ever seen, keyed by object identity so two different `Body` instances
are never confused even if a world reuses the same sizes (ruling R18).

What v1.1 removed, and why (plan header; design section 14): v1's
curiosity scored an action-blind `ActionModel` (`self.baseline`, shared
across bodies) and a matching per-body `NeedHead` (`baseline_head`)
against the core's own drifting code `z_next` -- a target that keeps
moving as the encoder itself learns, so the "progress" it measured was
partly just the encoder's own drift, not anything Bob's senses or needs
actually show. Both are gone. Curiosity now runs entirely through each
body's own `heads` (`ProgressHeads`, Task 1): a pair of predictors aimed
at the body's *raw* next senses and need changes, never the code. There
is exactly one `ActionModel` left (`self.model`), used only to predict
`z_next`/`dneeds` for planning and `Value`, same as always.

Since 26 December 2026 (`Config.own_knowhow`, findings_who_lives_best.md)
every body after his first also gets its own `ActionModel` and `Value`; the
encoder stays shared. `self.model` and `self.value` are the pair he was born
with and uses in his first body; what he uses now is on the bundle.

Agent-level state that is never reset by `attach` or by a new life (R18):
`h` (the fast code), `h_slow` (the slow reference code), `prev_action`,
`prev_needs`, `z` (the fast code of the latest observation) and `region`.
A `learning` flag (default `True`) lets a caller run the agent -- choose
actions, advance its recurrent state -- with no learning at all
(`run_life(..., learn=False)`); this module is what makes that flag
actually turn learning off everywhere it matters, not just in whether
`learn()` gets called.
"""

from __future__ import annotations

import numpy as np

from portable.body import Body, Obs, felt
from portable.config import Config
from portable.core import nn as nn_mod
from portable.core.encoder import Adapter, Encoder
from portable.core.heads import ProgressHeads
from portable.core.imagine import plan
from portable.core.model import ActionModel, NeedHead
from portable.core.progress import LearningProgress
from portable.core.replay import Replay
from portable.core.value import Value


class _BodyBundle:
    """Everything that is per-body, never shared with another body even
    when both are driven by the same shared core (ruling R18, extended by
    the v1.1 Task 3 brief): a fresh `Adapter`; a `NeedHead` for the real
    action model; `heads`, that body's own pair of curiosity predictors
    (`ProgressHeads`, Task 1 -- replaces v1's `baseline_head`, the
    action-blind `NeedHead` that scored the removed `agent.baseline`
    against the drifting code `z_next` instead of the body's own raw
    senses and need changes); and that body's own `LearningProgress`
    (its region index space is this body's alone, since `LearningProgress`
    validates action indices against one body's `n_actions`).

    v1's `lp_last` (an agent-side table of the most recent
    learning-progress signal per `(region, action)`) is gone too: `lp`
    itself now keeps exactly that last-signal table (and the body's
    felt maximum) internally, and answers the planner's "how interesting
    is this untried action" question directly through `lp.bonus`
    (Task 2's `LearningProgress.bonus`), so there is no second copy of
    the same bookkeeping to keep in sync here.
    """

    __slots__ = ("adapter", "head", "heads", "lp", "n_actions", "model", "value")

    def __init__(
        self,
        adapter: Adapter,
        head: NeedHead,
        heads: ProgressHeads,
        lp: LearningProgress,
        n_actions: int,
        model: ActionModel,
        value: Value,
    ) -> None:
        self.adapter = adapter
        self.head = head
        self.heads = heads
        self.lp = lp
        self.n_actions = n_actions
        self.model = model  # with `Config.own_knowhow` this body's own; else (and in his first body) the agent's
        self.value = value


class _ModelView:
    """A 2-argument `predict(z, a_emb)` view of the shared `ActionModel`
    bound to one body's own `NeedHead`, matching `imagine.py`'s
    `_ModelLike` protocol (ruling R18: "model_view.predict(z, a_emb) calls
    model.predict(z, a_emb, head)"). The planner never sees a `head` or a
    body at all -- it only ever calls `.predict(z, a_emb)`.
    """

    __slots__ = ("_model", "_head")

    def __init__(self, model: ActionModel, head: NeedHead) -> None:
        self._model = model
        self._head = head

    def predict(self, z: np.ndarray, a_emb: np.ndarray):
        return self._model.predict(z, a_emb, self._head)


class Agent:
    """Bob's one brain: a shared core plus one bundle per body it has been
    attached to (ruling R18). See the module docstring for what persists
    and what does not.
    """

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.rng = rng

        # The shared core (ruling R18): never touched by attach(), never
        # sized by any one body. v1.1, Task 3: the action-blind
        # `self.baseline` ActionModel that used to live here is gone --
        # curiosity's action-blind predictor now lives per-body, on each
        # bundle's own `heads.blind` (Task 1), aimed at raw senses/needs
        # instead of the shared core's own drifting code.
        self.encoder = Encoder(cfg, rng)
        self.model = ActionModel(cfg, rng)
        self.value = Value(cfg, rng)
        self.replay = Replay(cfg, rng)

        # Per-body bundles, keyed by a small int id assigned on first
        # attach(), with the body object itself kept alive in
        # `_body_refs` so Python can never reuse its `id()` for a
        # different body while this Agent still remembers it (R18:
        # "keep a reference so ids are never reused").
        self._identity_to_id: dict[int, int] = {}
        self._body_refs: dict[int, Body] = {}
        self._bundles: dict[int, _BodyBundle] = {}
        self._next_body_id = 0
        self._attached_id: int | None = None

        # Agent state that persists across every life and every body
        # (global constraint: "the agent has no reset"; R18 lists exactly
        # these six as what attach() must leave untouched).
        self.h = np.zeros(cfg.d_z, dtype=np.float64)
        self.h_slow = np.zeros(cfg.d_z, dtype=np.float64)
        self.prev_action: int | None = None
        self.prev_needs: np.ndarray | None = None
        self.z = np.zeros(cfg.d_z, dtype=np.float64)
        self.region: int | None = None

        self.learning = True

        # The most recent learn() call's model error and learning-progress
        # signal, read by run_life to build its model_err/lp_mean metrics
        # without learn() having to return anything itself.
        self.last_err_m = float("nan")
        self.last_lp_sig = 0.0

        # Finding I5b (final review): a minimal, clearly named test hook.
        # `learn()`'s own `z_after` (the re-encoded code of `obs_after`,
        # computed by `Encoder.peek`) is otherwise a local variable with
        # no other reason to be exposed; stashing it here is what lets a
        # test check the time-pairing property the design relies on --
        # that this `z_after` is exactly the `h` the *next* `act(obs2)`
        # call produces, since both compute the same encoder equations
        # over the same inputs with the same weights (`peek` in `learn`,
        # then `step` in the next `act`, with nothing in between that
        # trains the encoder's fast weights). `None` until the first
        # `learn()` call.
        self.last_z_after: np.ndarray | None = None

        # Stashed by act() for the learn() call that must immediately
        # follow it (never across a life's end, R18).
        self._pending: dict | None = None

    # ------------------------------------------------------------------
    # bodies
    # ------------------------------------------------------------------

    def attach(self, body: Body) -> int:
        """Attach `body`, returning its id. A body never seen before (by
        object identity) gets a fresh `Adapter`, a fresh `NeedHead`, a
        fresh `ProgressHeads` pair, and a fresh `LearningProgress`; a
        body seen before gets its own bundle back, unchanged. The shared
        core is never touched here (ruling R18); neither is any of the
        agent-level state listed in the class docstring.

        One piece of the shared `Encoder`'s own bookkeeping does have to
        be flushed on an actual switch, though: its truncated-BPTT window
        and the GRU's tape (Task 4) hold *raw per-step inputs*, sized by
        whichever adapter was driving `encoder.step` when each entry was
        appended. If fewer than `cfg.bptt` steps had accumulated before
        switching to a body of different sizes (Review Focus 5), the next
        `cfg.bptt`-th step would trigger `_learn_window` on a window that
        mixes two different widths, and `adapter.adapted`'s concatenation
        would raise a shape error. Clearing both here discards only an
        unfinished, not-yet-trained partial window -- the same mechanism
        `act()` already uses to keep the window bounded while not
        learning, not a new one, and not a signal to the agent about
        anything: the agent-level state above is left exactly alone.
        """

        key = id(body)
        body_id = self._identity_to_id.get(key)
        if body_id is None:
            body_id = self._next_body_id
            self._next_body_id += 1
            self._identity_to_id[key] = body_id
            self._body_refs[body_id] = body
            first = not self._bundles
            bundle = self._bundles[body_id] = _BodyBundle(
                adapter=Adapter(body.n_senses, body.n_needs, body.n_actions, self.cfg, self.rng),
                head=NeedHead(body.n_needs, self.cfg, self.rng),
                heads=ProgressHeads(body.n_senses + body.n_needs, self.cfg, self.rng),
                lp=LearningProgress(self.cfg, body.n_actions, self.rng),
                n_actions=body.n_actions,
                model=self.model,
                value=self.value,
            )
            if self.cfg.own_knowhow and not first:  # `spawn` leaves the brain's own dice where they are
                g, = self.rng.spawn(1)
                bundle.model, bundle.value = ActionModel(self.cfg, g), Value(self.cfg, g)

        if self._attached_id is not None and body_id != self._attached_id:
            self.encoder._window = []
            self.encoder._window_h0 = None
            self.encoder.gru.clear_tape()

        self._attached_id = body_id
        return body_id

    # ------------------------------------------------------------------
    # act
    # ------------------------------------------------------------------

    def act(self, obs: Obs) -> int:
        """Choose an action for `obs` (ruling R18, `act`'s five steps).

        Advances the recurrent code (`h`) through `Encoder.step`, with
        `_auto_train=self.learning` so no gradient step happens while not
        learning; when not learning, `step` still appends to its
        truncated-BPTT window and to the GRU's own tape (it has no
        `_auto_train`-gated way not to), and only its own training pass
        -- skipped here -- ever clears either, so this method clears both
        itself right after, keeping memory bounded for a life of any
        length while not learning (ruling R18's explicit instruction;
        `encoder.py` is not changed to add a public "clear without
        training" method, since reaching into these two attributes from
        here is the only change this ruling asks for).

        Advances the slow code (`h_slow`) unconditionally (it is a pure
        forward, so always keeping it current costs nothing and keeps the
        recurrent state continuous across learning/non-learning stretches
        alike); only the *region* lookup -- which moves a prototype -- is
        gated by `learning`. When not learning, curiosity is skipped
        outright (ruling R18 permits either "a lookup without moving
        prototypes" or "skip curiosity"; this picks the latter, simpler
        option and documents it here): `region` stays `None` and
        `lp_bonus` returns `0.0` for every action.
        """

        if self._attached_id is None:
            raise RuntimeError("Agent.act() called before Agent.attach(body)")
        bundle = self._bundles[self._attached_id]
        adapter = bundle.adapter
        cfg = self.cfg

        senses = np.asarray(obs.senses, dtype=np.float64)
        needs = np.asarray(obs.needs, dtype=np.float64)

        prev_needs = self.prev_needs
        if prev_needs is None or prev_needs.shape != needs.shape:
            # Controller ruling R21 (Task 10 fix round 1): self.prev_needs
            # belongs to whichever body last acted, which can have a
            # different number of needs than the body attached now
            # (Review Focus 5) -- the old shape found in review:
            # mismatched shapes either raise inside `needs - prev_needs`
            # (e.g. 2 -> 3 needs) or silently broadcast into a garbage
            # first dneeds (e.g. 1 -> 3 needs, which broadcasts instead of
            # raising). Falling back to zeros here is the same size check
            # "no previous observation yet" already uses at the very
            # start of a life (prev_needs is None then too); it tells the
            # agent nothing about *why* there is no usable "before", only
            # that there is none this step.
            dneeds = np.zeros_like(needs)
        else:
            dneeds = needs - prev_needs

        h_prev = self.h
        prev_action_in = self.prev_action
        if prev_action_in is not None and not (0 <= prev_action_in < adapter.n_actions):
            # self.prev_action is never reset on a body switch (ruling
            # R18), but a fresh adapter can have fewer actions than the
            # body this index was chosen in (Review Focus 5: bodies of
            # different sizes). An index the new adapter's act_emb has no
            # row for is architecturally meaningless here, exactly like
            # "no previous action yet" at the very start of a life -- so
            # it is treated the same way (a zero embedding), not given
            # any invented meaning. This is purely a bounds check against
            # adapter.n_actions, never against what the action *was*.
            prev_action_in = None

        h_new = self.encoder.step(
            adapter, senses, prev_action_in, dneeds, h_prev, _auto_train=self.learning
        )

        if not self.learning:
            # See the docstring above: step() always appends to its
            # window and to the GRU's tape; only _learn_window (skipped
            # here since _auto_train=False) ever clears them.
            self.encoder._window = []
            self.encoder._window_h0 = None
            self.encoder.gru.clear_tape()

        h_slow_new = self.encoder.code_slow(adapter, senses, prev_action_in, dneeds, self.h_slow)

        region: int | None = None
        if self.learning:
            region = bundle.lp.region(h_slow_new)

        if region is not None:
            lp = bundle.lp

            def lp_bonus(a: int) -> float:
                return lp.bonus(region, a)
        else:

            def lp_bonus(a: int) -> float:
                return 0.0

        model_view = _ModelView(bundle.model, bundle.head)
        chosen, _calls = plan(
            h_new,
            adapter.n_actions,
            adapter.act_emb,
            model_view,
            bundle.value,
            needs,
            lp_bonus,
            cfg,
            self.rng,
        )
        chosen = int(chosen)

        self._pending = {
            "body_id": self._attached_id,
            "h_prev": np.array(h_prev, copy=True),
            "prev_action_in": prev_action_in,
            "dneeds_in": np.array(dneeds, copy=True),
            "z": h_new,
            "region": region,
        }

        self.h = h_new
        self.h_slow = h_slow_new
        self.prev_action = chosen
        # A copy, not `needs` itself: `np.asarray(obs.needs, ...)` above
        # can return the caller's own array unchanged when its dtype
        # already matches, so storing it bare would let a body that
        # reuses its own needs buffer across steps silently corrupt
        # `self.prev_needs` after the fact (minor fix, Task 10 fix
        # round 1).
        self.prev_needs = np.array(needs, copy=True)
        self.z = h_new
        self.region = region

        return chosen

    # ------------------------------------------------------------------
    # learn
    # ------------------------------------------------------------------

    def learn(self, obs_before: Obs, a: int, obs_after: Obs) -> None:
        """Learn from one real transition (ruling R18's seven steps, with
        the curiosity step replaced per the v1.1 Task 3 brief): re-encode
        `obs_after` from the code `act()` stashed for `obs_before`; train
        the shared model against the real outcome; train this body's own
        `heads` (the action-aware/action-blind curiosity predictors,
        Task 1) on the same transition's *raw* target -- the next senses
        concatenated with the true need change, never the code -- and feed
        both heads' errors to this body's `LearningProgress`; TD-update
        `Value` with the body-feeling reward plus the learning-progress
        signal; store the raw step in `Replay`; run `cfg.replay_batch`
        replay updates (each through that sampled step's *own* body
        bundle, R18's "even when another body is attached"); and blend
        the slow reference copy toward the fast weights. Must be called
        exactly once per `act()` call, with that same call's `obs_before`.
        """

        if not self.learning:
            # Minor fix, Task 10 fix round 1: training while self.learning
            # is False used to happen silently (learn() itself never
            # checked the flag -- only run_life's own "if learn:" guard
            # kept it from being called). Raising here makes a caller
            # that bypasses run_life's guard fail loudly instead of
            # quietly training a "non-learning" agent.
            raise RuntimeError("Agent.learn() must not be called while self.learning is False")
        if self._pending is None:
            raise RuntimeError("Agent.learn() called without a preceding Agent.act()")
        pending = self._pending
        self._pending = None

        bundle = self._bundles[pending["body_id"]]
        adapter = bundle.adapter
        head = bundle.head

        z = pending["z"]
        region = pending["region"]

        needs_before = np.asarray(obs_before.needs, dtype=np.float64)
        needs_after = np.asarray(obs_after.needs, dtype=np.float64)
        dneeds_true = needs_after - needs_before

        z_after = self.encoder.peek(
            adapter, np.asarray(obs_after.senses, dtype=np.float64), a, dneeds_true, z
        )
        self.last_z_after = z_after  # test hook, finding I5b -- see __init__'s docstring

        a_emb = adapter.act_emb[a]

        err_m = bundle.model.learn(z, a_emb, z_after, dneeds_true, a, head)

        # Curiosity (Task 3 brief): the raw target both progress heads
        # chase is the body's own next senses plus its true need change --
        # never the core's own code (`z_after`), which keeps moving as the
        # encoder itself learns. `z` here is the same pre-action code
        # `self.model.learn` just used above (R18's "z = the pre-action
        # code from act"), not `z_after`.
        senses_after = np.asarray(obs_after.senses, dtype=np.float64)
        target = np.concatenate([senses_after, dneeds_true])
        e_a, e_b = bundle.heads.learn(z, a_emb, target)

        lp_sig = 0.0
        if self.learning and region is not None:
            lp_sig = bundle.lp.observe(region, a, e_a, e_b)

        felt_before = felt(needs_before)
        felt_after = felt(needs_after)
        is_terminal = bool(obs_after.done and float(np.max(needs_after)) >= 1.0 - 1e-9)
        r = self.cfg.reward_scale * (felt_before - felt_after) + lp_sig
        bundle.value.td_update(z, r, z_after, terminal=is_terminal)

        priority = 1e-3 + err_m + abs(self.cfg.reward_scale * (felt_before - felt_after))
        step = {
            "senses": np.asarray(obs_before.senses, dtype=np.float64),
            "prev_action": pending["prev_action_in"],
            "dneeds_in": pending["dneeds_in"],
            "h_prev": pending["h_prev"],
            "action": a,
            "needs": needs_before,
            "next_senses": np.asarray(obs_after.senses, dtype=np.float64),
            "next_needs": needs_after,
            "body": pending["body_id"],
            "terminal": is_terminal,
        }
        self.replay.add(step, priority=priority)

        # Prioritized replay trains the action model on surprising/high-stakes
        # transitions; uniform replay trains Value without priority bias.
        for sampled in self.replay.sample(self.cfg.replay_batch):
            self._replay_model_update(sampled)
        for sampled in self.replay.sample_uniform(self.cfg.replay_batch):
            self._replay_value_update(sampled)

        self.encoder.update_slow(adapter, self.cfg.slow_rate)

        self.last_err_m = err_m
        self.last_lp_sig = lp_sig

    def _replay_encode(self, step: dict) -> tuple[_BodyBundle, np.ndarray, np.ndarray, np.ndarray]:
        bundle = self._bundles.get(step["body"])
        if bundle is None:
            raise RuntimeError(
                f"Agent._replay_update: no bundle for body id {step['body']!r} "
                "(this Agent never attached a body with that id)"
            )
        adapter_b = bundle.adapter
        fresh = self.cfg.refresh and "moment" in step
        h_prev = self.replay.inner_state(step["moment"]) if fresh else step["h_prev"]
        z_t = self.encoder.peek(adapter_b, step["senses"], step["prev_action"], step["dneeds_in"], h_prev)
        if fresh:
            self.replay.refresh_next(step["moment"], z_t)
        dneeds_step = step["next_needs"] - step["needs"]
        z_t1 = self.encoder.peek(
            adapter_b, step["next_senses"], step["action"], dneeds_step, z_t
        )
        return bundle, z_t, z_t1, dneeds_step

    def _replay_model_update(self, step: dict) -> None:
        """Train `ActionModel` + `NeedHead` from one prioritized replay step."""
        bundle, z_t, z_t1, dneeds_step = self._replay_encode(step)
        a_emb = bundle.adapter.act_emb[step["action"]]
        bundle.model.learn(z_t, a_emb, z_t1, dneeds_step, step["action"], bundle.head)

    def _replay_value_update(self, step: dict) -> None:
        """Train `Value` from one uniformly sampled replay step with terminal mask."""
        bundle, z_t, z_t1, _dneeds_step = self._replay_encode(step)
        r = self.cfg.reward_scale * (felt(step["needs"]) - felt(step["next_needs"]))
        bundle.value.td_update(z_t, r, z_t1, terminal=bool(step.get("terminal", False)))

    def _replay_update(self, step: dict) -> None:
        """Combined model + value replay update from a sampled raw step."""
        self._replay_model_update(step)
        self._replay_value_update(step)

    # ------------------------------------------------------------------
    # size
    # ------------------------------------------------------------------

    def n_params(self) -> int:
        """The shared core's learned numbers plus the currently attached
        body's own bundle (ruling R18: "the core plus the currently
        attached body's bundle (document it)"). Raises if no body is
        attached yet -- there is then no "currently attached bundle" to
        include, which is itself the sign of a caller's bug, not a case
        to paper over with a silent core-only count.

        v1.1, Task 3: `self.baseline` is gone from the core; `bundle.heads`
        (the two curiosity predictors) replaces `bundle.baseline_head` in
        the body's own count. `ProgressHeads` itself holds no unified
        `params` dict (its two predictors, `heads.action` and
        `heads.blind`, are fully separate networks, each with its own --
        see `heads.py`'s module docstring for why), so both are listed
        here individually, exactly as `nn_mod.n_params` expects.
        """

        if self._attached_id is None:
            raise RuntimeError("Agent.n_params() called before Agent.attach(body)")
        bundle = self._bundles[self._attached_id]
        modules = [self.encoder.gru, bundle.model, bundle.value, bundle.adapter, bundle.head, bundle.heads.action, bundle.heads.blind]
        return nn_mod.n_params(modules)
