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
    reward_scale: float = 10.0
    gamma: float = 0.97
    # "A curiosity that wakes up" (design/portable_brain/study_curiosity_wake_frozen.md): what makes an action he already
    # tried pull again. "stale" with 300 was adopted 23 Dec 2026 (studies/curiosity_wake/findings.md); "off" is the rule
    # before it, unchanged. Only `LearningProgress.bonus` reads these.
    lp_wake: str = "stale"  # "off" | "stale" | "surprise"
    lp_stale_t: int = 300  # visits to a situation until an old test is fully stale
    lp_alarm_q: float = 5.0  # standard errors above what he is used to that ring the alarm
    # Who lives best when he goes away and comes home (design/portable_brain/study_who_lives_best_frozen.md): adopted
    # 26 Dec 2026 with the creator's yes (findings_who_lives_best.md). `before_here()` below is Bob before it.
    # How the older half of the relived moments is picked: "surprise" (by surprise), "even" (one like the other), "half"
    # (in turn, one evenly, one by surprise), "here" (as "half", but surprise only counts for the body he is in; a moment
    # of another body comes up as often as if all were picked evenly).
    relive: str = "here"
    refresh: bool = True  # a relived moment leaves its fresh inner state in the moment that came after it
    own_knowhow: bool = True  # every body after the first gets its own predictor and scorer; False: one pair for all


def before_here() -> Config:
    """Bob as he was until 26 Dec 2026. The studies made with him import this under the name `Config`."""
    return Config(relive="surprise", refresh=False, own_knowhow=False)


CONFIG = Config()
