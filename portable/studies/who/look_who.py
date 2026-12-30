"""The first count of the look at who is who: exactly the lines of design/portable_brain/who_is_who_v1.md. Written before the first counted practice Bob."""
import json

import numpy as np

from bob_who import BOBS, WHO, file

T975 = {3: 4.303, 4: 3.182, 6: 2.571, 8: 2.365, 12: 2.201, 16: 2.131, 20: 2.093, 24: 2.069}
BEFORE, AFTER = (6_000, 8_000), (14_000, 16_000)


def score(r, pose, when):
    """Towards minus away, of 100 (18 tries in one exam), mean over the two exams and the three hungers."""
    return 100 / 18 * np.mean([np.sum([a - b for a, b in e[pose]]) for t, e in r["exams"] if t in when])


def span(v):
    v = np.asarray(v, float)
    h = T975.get(len(v), 2.07) * v.std(ddof=1) / len(v) ** .5
    return v.mean(), v.mean() - h, v.mean() + h


say = lambda v: "{:+.0f} [{:+.0f}, {:+.0f}]".format(*span(v))


def show():
    for who in WHO:
        S = [i for i in BOBS if all(file(who, k, i).exists() for k in (0, 1))]
        if len(S) < 3:
            continue
        R = [[json.loads(file(who, k, i).read_text()) for k in (0, 1)] for i in S]
        get = lambda pose, when: np.array([np.mean([score(r, pose, when) for r in two]) for two in R])
        f, f2, e, e2 = (get(p, w) for p in ("fruit", "empty") for w in (BEFORE, AFTER))
        t, l, x = (get(p, BEFORE) for p in ("taker", "leaver", "stranger"))
        L1, L2, L3, L5 = (span(v)[1] > 0 for v in (f, f2, e, e2))
        shuns, likes = span(t)[2] < 0 and span(t - x)[2] < 0, span(l)[1] > 0 and span(l - x)[1] > 0
        print(f"\n{who}, {len(S)} practice Bobs, each in two lives. Of 100 tries: to the leaver minus to the taker (alone: towards minus away)")
        print(f"  newborn, with fruit {say(get('fruit', (2,)))}\n  1. with fruit, before the change      {say(f)}  {'YES' if L1 else 'no'}\n  2. after they changed roles           {say(f2)}  {'YES, he turned round' if L2 else 'no'}\n  3. the two without any fruit          {say(e)}  {'YES' if L3 else 'no'};  after the change {say(e2)}  {'YES' if L5 else 'no'}")
        print(f"  4. one alone: the taker {say(t)}, the leaver {say(l)}, a stranger {say(x)}; taker minus stranger {say(t - x)}, leaver minus stranger {say(l - x)}: {'SHUNS THE TAKER' if shuns else 'does not shun the taker'}, {'SEEKS THE LEAVER' if likes else 'does not seek the leaver'}")
        print("  =>", "not shown that he tells them apart" if not L1 else "he learned who takes" + (", and learned it anew when they changed roles" if L2 else ", not shown that he learns it anew") + ("; also where there is nothing to eat" if L3 else "; only where there is food") + (". HE SHUNS THE ONE WHO TAKES" if L3 and L5 and shuns else ""))
        life = np.array([[[q[1:] for q in r["life"]] for r in two] for two in R]).mean((0, 1))
        for a, b, name in ((0, 1, "first 1,000 steps"), (6, 8, "6,000 to 8,000"), (8, 9, "just after the change"), (14, 16, "14,000 to 16,000")):
            print("     in his life, {:22s} eats in {:.0f} of 100 scenes, goes to the leaver's side {:.0f}, the taker's {:.0f}, hunger {:.2f}".format(name, *life[a:b].mean(0)))
        print(f"     bodies used {np.mean([[r['bodies'] for r in two] for two in R]):.0f}")
