"""One global settings object for the portable brain.

Values are chosen later by a pilot on the button world only (design v2,
section 10: "one global set for every world and body, chosen by a pilot on
the button world only"). Until that pilot runs, the defaults below are the
builder's starting values, listed verbatim in the Task 1 brief.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    d_in: int = 16
    d_z: int = 24
    d_a: int = 6
    hidden: int = 32
    lr: float = 1e-3
    bptt: int = 16
    slow_rate: float = 0.005
    replay_size: int = 5000
    replay_batch: int = 16
    replay_old_share: float = 0.5
    depth: int = 3
    top_k: int = 3
    budget: int = 60
    lp_slow: float = 0.002
    lp_fast: float = 0.02
    lp_protos: int = 8
    lp_window: int = 200
    reward_scale: float = 10.0
    gamma: float = 0.97


CONFIG = Config()
