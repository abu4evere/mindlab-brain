"""The body-brain contract.

A body gives the brain, each step, three runtime-sized streams: a vector of
unlabeled sense values, a few need values (each a badness in [0, 1], worst
at 1), and a set of anonymous actions (design v2, section 3, principle 2).
Nothing else crosses this boundary: no labels, no coordinates, no "you
moved", no "the world changed" (design v2, section 3, principles 2 and 5).

The core (`portable/core/`) only ever depends on this module, never on a
concrete world in `portable/worlds/`.
"""

from typing import NamedTuple, Protocol

import numpy as np


class Obs(NamedTuple):
    """One observation handed from a body to the brain.

    senses: a 1-D array of unlabeled sense values, length `body.n_senses`.
    needs: a 1-D array of badness values in [0, 1], length `body.n_needs`;
        0 is the need's set point, 1 is as bad as the body lets it get.
    done: whether the life ended on this step (the run loop's concern, not
        the agent's: the agent is never told a life ended, design v2
        section 3, principle 4 and global constraint "the agent has no
        reset").
    """

    senses: np.ndarray
    needs: np.ndarray
    done: bool


class Body(Protocol):
    """What any world must implement to plug into the portable brain
    (design v2, section 12): a small class with runtime sizes and two
    methods, nothing else.

    Body-identity rule (finding I4): `Agent` keys its per-body bundles
    (adapter, need heads, learning progress) by the Python object
    identity of the `Body` instance it is attached to (`Agent.attach`),
    never by anything about the body's content or sizes. A caller that
    builds a fresh `Body` object for every life -- e.g. `for k in
    range(n): run_life(agent, MyWorld(), k)` -- therefore gives the
    agent a brand-new, newborn bundle on every single life instead of
    letting it learn across lives, and grows the agent's bundle table
    without bound (one entry per life, forever). Construct (or reuse)
    one `Body` object per body and pass that *same* object into every
    `run_life` call across that body's lives; build a second object only
    when you actually mean a different body.
    """

    n_senses: int
    n_needs: int
    n_actions: int

    def reset(self, seed: int) -> Obs:
        """Start (or restart) a life with this seed; returns the first Obs."""
        ...

    def step(self, a: int) -> Obs:
        """Take anonymous action `a` (an index in [0, n_actions)); returns
        the next Obs.
        """
        ...


def felt(needs: np.ndarray) -> float:
    """The brain's one built-in drive: felt badness is the sum of squares of
    the needs (design v2, section 10: "the brain's felt badness is the sum
    of squares, as today's drive (s^2 + f^2), with no brain-side
    weighting").
    """

    return float(np.sum(np.square(needs)))


def check_obs(obs: Obs, body: Body) -> Obs:
    """Reject an Obs that a buggy world could not honestly produce, with a
    clear error, rather than let the agent learn from garbage (Review Focus
    2). Raises ValueError on:
    - senses or needs of the wrong shape for `body`;
    - any NaN or infinite value in senses or needs;
    - any need outside [0, 1].

    Returns `obs` unchanged when it passes.
    """

    senses = np.asarray(obs.senses)
    needs = np.asarray(obs.needs)

    if senses.shape != (body.n_senses,):
        raise ValueError(
            f"senses has shape {senses.shape}, expected ({body.n_senses},)"
        )
    if needs.shape != (body.n_needs,):
        raise ValueError(
            f"needs has shape {needs.shape}, expected ({body.n_needs},)"
        )

    if not np.all(np.isfinite(senses)):
        raise ValueError("senses contains NaN or infinite values")
    if not np.all(np.isfinite(needs)):
        raise ValueError("needs contains NaN or infinite values")

    if np.any(needs < 0.0) or np.any(needs > 1.0):
        raise ValueError(f"needs outside [0, 1]: {needs}")

    return obs
