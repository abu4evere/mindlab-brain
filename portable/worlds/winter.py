"""A COPY of the growing land for one question: can a Bob learn in his own life that winter comes? (design/portable_brain/winter_copy_v1.md; the creator's yes, 30 Dec 2026, to a copy with practice Bobs only, a short year that turns slowly, and fat that makes hunger rise more slowly.)
The land of the people (growing.py) is not changed. Two laws are other here:
  year   how fast fruits ripen goes up and down like a wave, 1 at midsummer, `cold` at midwinter, once in `year` steps. Before: a sudden switch every 2,000 steps. Nothing tells anybody the day
  fat    a body lives on its fat all the time, 1/`burn` of it each step, and so much slower his hunger rises. Before: fat only burned when hunger was at its worst (that still holds, for what is left)
  heavy  ADDED 30 December on the creator's yes ("yes build the land where fat is heavy"): a step in which a body walks costs 1 + `weight` x its fat times the hunger, fat counted in whole hungers; standing still costs no more than before. The same all the year
Nobody is told any of it, and no sense says how fat one is. `turning(Base)` makes such a land out of growing.Ground or of the faster one the Bobs live in (studies/growing/long.py)."""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, pi

from portable.worlds.growing import More


@dataclass(frozen=True)
class Turning(More):
    year: int = 800
    wave: bool = True               # False: the old switch
    burn: float = 400               # steps in which fat would be gone but for a third (1/e); 0: the old law
    still: bool = False             # no seasons at all: always the middle of the wave (a control)
    weight: float = 0.0             # how much more a walking step costs for each whole hunger of fat; 0: fat weighs nothing


def phase(t, laws):
    """0 midsummer, .25 the middle of autumn, .5 midwinter, .75 the middle of spring."""
    return (t / laws.year) % 1


def turning(Base):
    class Wave(Base):
        def _new(self, parent, fat):
            b = super()._new(parent, fat)
            if b and not hasattr(type(b), "lean"):
                b.__class__ = lean(type(b))
            return b

        def _pass(self):
            L, high = self.laws, self.t
            if not L.wave and not L.still:
                return super()._pass()
            self._pace = L.cold + (1 - L.cold) * (.5 if L.still else (1 + cos(2 * pi * phase(high, L))) / 2)
            super()._pass()

        @property
        def pace(self):                                                     # growing.py sets its own switch each step; here the wave counts
            return self._pace if self.laws.wave or self.laws.still else self._switch

        @pace.setter
        def pace(self, v):
            self._switch = v
    return Wave


KNOWN = {}


def lean(Body):
    if Body not in KNOWN:
        class Lean(Body):
            lean, walks = True, False

            def _move(self, a):
                self.walks = a < 3
                super()._move(a)

            def cost(self):
                """Hunger of one step, more when he walks with fat on him, less what the fat gives."""
                L, all_ = self.land.laws, super().cost()
                if self.walks and L.weight:
                    all_ *= 1 + L.weight * self.fat
                give = min(all_, self.fat / L.burn) if L.burn else 0.0
                self.fat -= give
                return all_ - give
        KNOWN[Body] = Lean
    return KNOWN[Body]
