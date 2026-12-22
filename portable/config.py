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
    lp_protos: int = 8
    lp_window: int = 20
    # Curiosity v1.2 (design: curiosity_v1_2_draft.md): situations that split where Bob's own prediction errors differ.
    # Off by default, so v1.1 is unchanged unless switched on.
    lp_split: bool = False
    lp_split_n: int = 40          # codes to choose a cut, then as many new ones to confirm it
    lp_split_min: int = 15        # at least this many codes on each side of a cut
    lp_split_k: float = 2.0       # confirmed if the halves differ by more than k standard errors
    lp_max_situations: int = 16   # ceiling on situations per body
    reward_scale: float = 10.0
    gamma: float = 0.97


CONFIG = Config()
