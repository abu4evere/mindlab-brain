"""V2-29b: a what-and-when memory for the delay wall (questions.md, V229b-frozen).

V2-29's world, loop, tests and felt ledger, with a second blame memory, HAZ (fast/adult.cpp rule 3; the Python reference
below uses score_memory.Haz, the exact rule replayed in stage 1). Arms (the delay after the dash: S = 14, L = 42):
  MEM-S / MEM-L     V2-29's MEM (reused if seeds 1-2 reproduce)      FELT-S / FELT-L   V2-29's FELT (likewise)
  HAZ-S / HAZ-L     HAZ, no felt ledger                               HAZF-S / HAZF-L   HAZ with V2-29's felt ledger
  python v229b.py job ARM SEED    adult phase (1M) and tests on the C++ engine -> output/adult, output/test
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "V229"))
import v229  # noqa: E402
from v229 import v228, W, np  # noqa: E402
from score_memory import Haz  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
v228.ADULT_LANDS = 88_000_000                   # V2-29's adult lands: the same lands for every arm (paired)


class HazWorld(v229.FeltWorld):
    """V2-29's world with the what-and-when memory as the table's hurt (map channel, felt lookup, measures)."""
    def __init__(self, land, R):
        self.haz = Haz()
        super().__init__(land, R)
        self.haz.hist = self.hist                # every bite (step, colour), the list the world already keeps

    def blame(self, n):                          # HAZ has no blame split
        pass

    def hurt_of(self, c):
        return self.haz.hurt(c)

    def step(self, a):
        out = super().step(a)
        self.haz.step(self.t, 1 if self.harm_now > 0 else 0)
        return out

    def obs_map(self):
        m = super().obs_map()
        hz = np.array([self.haz.hurt(c) for c in range(8)])
        m[5] = np.where(self.m_seen, hz[self.code_map()], 0.0)
        return m


HazBump = v228.v226.v28.make_bump_world(HazWorld)
_v229_configure = v229.configure


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    if kind in ("MEM", "FELT"):
        return _v229_configure(arm, seed, bumps)
    _v229_configure(f"MEM-{dl}", seed, bumps)
    v228.RULE["kind"] = "HAZ"
    W.World = HazBump if bumps else HazWorld
    v229.FELT["mode"], v229.FELT["gamma"] = ("FELT" if kind == "HAZF" else "NONE"), 0.97


v229.configure = configure                       # v229's loop, tests and runner use this configure


def test_lives(A, lands, safe_mode=False, sick_on=True):
    """v229.test_lives, plus the gap HAZ found for the poison (HAZ arms)."""
    out = []
    for ls in lands:
        pw = W.World(W.make_land(ls), v228.R3.regrowth())
        A.start(pw, sick_on=sick_on)
        A.set_rng(np.random.default_rng(ls))
        r = {"land": ls, **A.test_life(safe_mode), **A.v229_stats()}
        if v228.RULE["kind"] == "HAZ":
            r["haz_gap_poison"] = A.haz_gap(pw.c_poison)
        out.append(r)
    return out


v229.test_lives = test_lives


def repro(arm, seed):
    """Reproduction check of a reused V2-29 arm: its adult phase again on this build, into output/repro."""
    v229.adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


def job(arm, seed):
    v229.adult_c(arm, seed)
    v229.test_c(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
    elif a[1] == "test":                         # re-test a reused V2-29 brain (copied into output/adult)
        v229.test_c(a[2], int(a[3]))
    elif a[1] == "repro":
        repro(a[2], int(a[3]))
