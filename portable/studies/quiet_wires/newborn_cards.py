"""After the count of rule 6, asked by the second counter: do the 72 Bobs of the three cards know anything in those worlds before they have lived? The same Bobs, the same exam at home, zero steps of life. Told, decides nothing.
  python newborn_cards.py"""
import numpy as np

import night as N
import secret
from night import L, W

CARDS, B = ("7,3,3,normal,8500", "5,3,4,short,4000", "11,1,1,far,11500"), []
for i, card in enumerate(CARDS):
    (place, away), was = secret.read(card), N.by_dice
    N.by_dice = lambda s: ((place, place), away)
    x = N.bal(np.array([N.Worm(s, "soft big long").exam(W.HOME) for s in range(5152 + 24 * i, 5176 + 24 * i)], float)[..., 0])
    N.by_dice = was
    B.append(x)
    print(card, "newborn", L.interval(x), flush=True)
print("all 72 newborns", L.interval(np.concatenate(B)))
