"""The first count of the two halves of a voice: exactly the lines of design/portable_brain/voice_v1.md. Written before the first practice Bob."""
import json

import numpy as np

from half import BOBS, WAYS, WHO, file

T975, LATE = {3: 4.303, 4: 3.182, 6: 2.571, 8: 2.365, 12: 2.201, 16: 2.131, 20: 2.093, 24: 2.069}, (8_000, 10_000)


def score(r, pose, when):
    """come: towards minus away, of 100 tries; call: calls in 100 steps. Mean over the two exams and the three hungers."""
    v = [e[pose] for t, e in r["exams"] if t in when]
    return 100 * np.mean([[(a - b) / 6 for a, b in x] for x in v]) if r["half"] == "come" else 100 * np.mean(v) / 24


def span(v):
    v = np.asarray(v, float)
    h = T975.get(len(v), 2.07) * v.std(ddof=1) / len(v) ** .5
    return v.mean(), v.mean() - h, v.mean() + h


say = lambda v: "{:+.0f} [{:+.0f}, {:+.0f}]".format(*span(v))
over = lambda v: span(v)[1] > 0


def show():
    for who in WHO:
        for half in ("come", "call"):
            N = [i for i in BOBS if all(file(who, half, w, i).exists() for w in WAYS)]
            if len(N) < 3:
                continue
            R = {w: [json.loads(file(who, half, w, i).read_text()) for i in N] for w in WAYS}
            get = lambda w, pose, when=LATE: np.array([score(r, pose, when) for r in R[w]])
            print(f"\n{who}, half {half}, {len(N)} practice Bobs, each in all three ways")
            if half == "come":
                a, b = get("now", "empty"), get("now", "empty") - get("other", "empty")
                print(f"  A1. a sound from an empty place: towards minus away, of 100 tries   {say(a)}  {'YES' if over(a) else 'no'}\n  A2. ... more than who heard sounds that told nothing               {say(b)}  {'YES' if over(b) else 'no'}")
                print("  =>", "HE LEARNED TO COME TO A CALL" if over(a) and over(b) else "he goes to a sound, not shown that he learned it from the calls" if over(a) else "not shown that he learned to come")
                live = {w: np.array([np.mean([q[3] - q[4] for q in r["life"][8:]]) for r in R[w]]) for w in WAYS}
                print("     told: in his life, scenes with a closed fruit, of 100: to its side minus to the other " + "; ".join(f"{w} {say(v)}" for w, v in live.items()))
                for w in WAYS:
                    print(f"     told: {w:5s} newborn, empty place {say(get(w, 'empty', (2,)))}; empty place {say(get(w, 'empty'))}; two bodies, one calls {say(get(w, 'two'))}")
            else:
                a, b = get("now", "closed") - get("other", "closed"), get("now", "closed") - get("now", "beside")
                print(f"  B1. calls in 100 steps beside a closed fruit, the other far: more than who got as many visits, called or not  {say(a)}  {'YES' if over(a) else 'no'}\n  B2. ... more than where the other already stands beside it                                        {say(b)}  {'YES' if over(b) else 'no'}")
                print("  =>", "HE LEARNED TO CALL WHEN HE NEEDS ANOTHER" if over(a) and over(b) else "he learned that calling pays, not shown that he calls only when he needs another" if over(a) else "not shown that he learned to call")
                print(f"     told: now, closed minus ripe {say(get('now', 'closed') - get('now', 'ripe'))}; closed, now minus never {say(get('now', 'closed') - get('never', 'closed'))}")
                for w in WAYS:
                    print(f"     told: {w:5s} newborn, closed {say(get(w, 'closed', (2,)))}; closed {say(get(w, 'closed'))}; ripe {say(get(w, 'ripe'))}; nothing {say(get(w, 'nothing'))}; closed, the other already there {say(get(w, 'beside'))}")
            for w in WAYS:
                L = np.array([[[np.nan if x is None else x for x in q] for q in r["life"]] for r in R[w]])
                for a, b, name in ((0, 1, "first 1,000 steps"), (8, 10, "8,000 to 10,000")):
                    m = np.nanmean(L[:, a:b], (0, 1))
                    print(f"     in his life, {w:5s} {name:18s} of 100 scenes with a closed fruit he eats in {m[1]:.0f}, ripe {m[2]:.0f}; " + (f"goes to the right side {m[3]:.0f}, the other {m[4]:.0f}" if half == "come" else f"calls in a scene, closed {m[5] / 100:.1f}, ripe {m[6] / 100:.1f}; the other came {m[7]:.0f}") + f"; hunger {m[8]:.2f}")
                print(f"     bodies used, {w}: {np.mean([r['bodies'] for r in R[w]]):.0f}")
