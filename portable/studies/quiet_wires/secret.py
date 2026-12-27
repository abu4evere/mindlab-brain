"""Rule 6 of the worm exam (design/portable_brain/worm_exam_v3.md): the creator's secret worlds. Written before anybody but the creator knows a card; only the numbers of the cards are typed in, in this order: room size, good foods, bad foods, how far smells carry, steps away.
  python secret.py run 6 5152 "soft big" 7,2,2,normal,6000 9,1,3,far,3000 5,4,1,short,9000        (an example, not the cards)
  python secret.py show 5152 "soft big" ...the same cards
Every card gets 24 new Bobs, one after the other from the first number on. A card's room, foods and reach hold for his home and for the other place; the smells and which food is good are by dice, Bob by Bob, as in every worm world.
Lives: him; his twin who never leaves; random moves. THE RULE: on every card he is above 0 with the whole 95% interval, before he leaves and after living elsewhere."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from dial import CARD
from night import L, W

EACH = 24
OUT = N.OUT.with_name("worm_secret")


def read(card):
    size, good, bad, reach, away = card.split(",")
    p, away = (int(size), int(good), int(bad), reach.strip()), int(away)
    for n, v in zip(("size", "good", "bad"), p):
        assert CARD[n][0] <= v <= CARD[n][1], (n, v)
    assert p[3] in CARD["reach"] and CARD["away"][0] <= away <= CARD["away"][1], card
    return p, away


def file(card, part, arm, seed):
    return OUT / card.replace(",", "_") / arm.replace(" ", "_") / f"{part}_{seed}.json"


def one(job):
    card, part, arm, seed = job
    (place, away), was, ex = read(card), N.by_dice, {}
    N.by_dice = lambda s: ((place, place), away)                            # the card in place of the dice; everything else is his exam life
    try:
        life = N.Worm(seed, arm)
    finally:
        N.by_dice = was
    home = life.go(W.HOME, 6_000)[-2_000:]
    if life.ag:
        ex["before"] = life.exam(W.HOME)
        life.go(W.HOME if part == "stay" else W.AWAY, away)
        ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
    p = file(card, part, arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps({"home": [1_000 * home[:, 2].mean(), 1_000 * home[:, 3].mean()], "exams": ex}))
    p.with_suffix(".part").replace(p)


if __name__ == "__main__":
    a = sys.argv[2:]
    first, arm, cards = (int(a[1]), a[2], a[3:]) if sys.argv[1] == "run" else (int(a[0]), a[1], a[2:])
    S = {c: range(first + EACH * i, first + EACH * (i + 1)) for i, c in enumerate(cards)}
    for c in cards:
        read(c)
    if sys.argv[1] == "run":
        jobs = [(c, p, q, s) for c in cards for s in S[c] for p, q in (("worm", arm), ("stay", arm), ("worm", "random")) if not file(c, p, q, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives")
    else:
        I, good = np.random.default_rng(0).integers(EACH, size=(10_000, EACH)), []
        for c in cards:
            J = lambda p, q: [json.loads(file(c, p, q, s).read_text()) for s in S[c]]
            him, twin, dice = J("worm", arm), J("stay", arm), J("worm", "random")
            print(f"card {c}: {arm}, {EACH} Bobs ({S[c][0]}-{S[c][-1]}); 100 = always the good food, 0 = guessing; 95% interval")
            for n in ("before", "after", "other place"):
                x = N.bal(np.array([d["exams"][n] for d in him], float)[..., 0])
                ok = np.percentile(x[I].mean(1), 2.5) > 0
                good += [ok] if n != "other place" else []
                print(f"  {'PASS' if ok else 'FAIL'}{'' if n != 'other place' else ' (told, does not count)'}  {n:12s} {L.interval(x)}")
            print(f"  told: his twin who never left {L.interval(N.bal(np.array([d['exams']['after'] for d in twin], float)[..., 0]))}; good bites of 1,000 steps {np.mean([d['home'][0] for d in him]):.0f}, random moves {np.mean([d['home'][0] for d in dice]):.0f}")
        print("RULE 6:", "PASS" if all(good) and len(cards) == 3 else "FAIL" if len(cards) == 3 else "needs three cards")
