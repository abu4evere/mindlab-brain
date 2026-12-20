"""The button world (plan Task 2): N anonymous buttons and M binary lamps.

Dealt anew on every `reset` (design v2 section 10's first proposed world):
each button gets one role -- feeder, switch, noise or nothing -- and the
feeder's enabling lamp plus every switch's target lamp are assigned too, all
permuted per land so meanings never carry over between lives. What Bob keeps
across lives is how to learn fast, never the buttons' meanings.

`roles` and `lamp_of` are exposed on the instance for tests only; the brain
never reads a world's attributes beyond the `Body` contract (`n_senses`,
`n_needs`, `n_actions`, `reset`, `step`).
"""

from __future__ import annotations

import numpy as np

from portable.body import Body, Obs


class ButtonWorld(Body):
    """A body with `n_buttons` anonymous buttons and `n_lamps` binary lamps
    as the senses, and one need, hunger.
    """

    def __init__(
        self,
        n_buttons: int = 5,
        n_lamps: int = 6,
        life: int = 3000,
        hunger_rate: float = 1 / 300,
        meal: float = 0.3,
    ):
        if n_buttons < 2:
            raise ValueError("ButtonWorld needs at least 2 buttons")

        self.n_buttons = n_buttons
        self.n_lamps = n_lamps
        self.life = life
        self.hunger_rate = hunger_rate
        self.meal = meal

        self.n_senses = n_lamps
        self.n_needs = 1
        self.n_actions = n_buttons

        # Dealt by reset(); exposed for tests only, never read by the brain.
        self.roles: list[str] = []
        self.lamp_of: np.ndarray = np.full(n_buttons, -1, dtype=int)
        self.enabling_lamp: int = -1

        self._rng: np.random.Generator | None = None
        self._lamps = np.zeros(n_lamps)
        self._hunger = 0.3
        self._step_count = 0
        self._done = False

    def _role_counts(self) -> list[str]:
        """One role per button: with 5 buttons, exactly 1 feeder, 2 switches,
        1 noise, 1 nothing (plan Task 2). There is always exactly one
        feeder (the feeder-enabling-lamp mechanism needs exactly one), and
        the remaining buttons are scaled proportionally across switch,
        noise and nothing, with at least one switch (`__init__` already
        rejects `n_buttons < 2`, so a switch always fits in what's left).
        """

        n = self.n_buttons
        n_feeder = 1
        remaining = n - n_feeder

        n_switch = max(1, round(remaining * 0.5))
        n_noise = max(0, round(remaining * 0.25))
        n_nothing = remaining - n_switch - n_noise

        if n_nothing < 0:
            short = -n_nothing
            take = min(short, n_noise)
            n_noise -= take
            short -= take
            if short > 0:
                take = min(short, n_switch - 1)
                n_switch -= take
                short -= take
            n_nothing = remaining - n_switch - n_noise

        roles = (
            ["feeder"] * n_feeder
            + ["switch"] * n_switch
            + ["noise"] * n_noise
            + ["nothing"] * max(0, n_nothing)
        )
        assert len(roles) == n, (
            f"_role_counts built {len(roles)} roles for {n} buttons"
        )
        return roles

    def reset(self, seed: int) -> Obs:
        self._rng = np.random.default_rng([seed, 235])
        rng = self._rng

        roles = self._role_counts()
        order = rng.permutation(len(roles))
        self.roles = [roles[i] for i in order]

        self.lamp_of = np.full(self.n_buttons, -1, dtype=int)
        self.enabling_lamp = int(rng.integers(self.n_lamps))

        switch_idxs = [i for i, r in enumerate(self.roles) if r == "switch"]
        feeder_idxs = [i for i, r in enumerate(self.roles) if r == "feeder"]

        # exactly one switch is wired to the feeder's enabling lamp
        enabling_switch = int(rng.choice(switch_idxs))
        for i in switch_idxs:
            if i == enabling_switch:
                self.lamp_of[i] = self.enabling_lamp
            else:
                self.lamp_of[i] = int(rng.integers(self.n_lamps))

        for i in feeder_idxs:
            self.lamp_of[i] = self.enabling_lamp

        self._lamps = np.zeros(self.n_lamps)
        self._hunger = 0.3
        self._step_count = 0
        self._done = False

        return self._obs()

    def _obs(self) -> Obs:
        hunger = float(np.clip(self._hunger, 0.0, 1.0))
        return Obs(
            senses=self._lamps.copy(),
            needs=np.array([hunger]),
            done=self._done,
        )

    def step(self, a: int) -> Obs:
        if self._done:
            raise RuntimeError("step() called after the life ended; call reset()")

        self._step_count += 1
        self._hunger += self.hunger_rate

        role = self.roles[a]
        if role == "feeder":
            lamp = self.lamp_of[a]
            if self._lamps[lamp] == 1.0:
                # Floored at 0 (finding C1): without this, internal hunger
                # can run arbitrarily negative (observed as low as -440
                # over many lands) while the *reported* need is still
                # clipped to [0, 1] by `_obs` -- the world would then bank
                # hidden, unlimited food that no later hunger rise could
                # ever work off honestly.
                self._hunger = max(0.0, self._hunger - self.meal)
                self._lamps[lamp] = 0.0
        elif role == "switch":
            lamp = self.lamp_of[a]
            self._lamps[lamp] = 1.0 - self._lamps[lamp]
        elif role == "noise":
            lamp = int(self._rng.integers(self.n_lamps))
            self._lamps[lamp] = 1.0 - self._lamps[lamp]
        # "nothing": no effect beyond the hunger rise above.

        if self._hunger >= 1.0 - 1e-9 or self._step_count >= self.life:
            self._done = True

        return self._obs()
