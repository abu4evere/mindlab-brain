"""Look 28b (25 Dec 2026): why does home still sink slowly? Added after look 28 was read, on the same 48 old Bobs; not a test.
  python long_rest_look.py run [workers]
  python long_rest_look.py show
Look 28: after 2,000 / 6,000 / 12,000 / 20,000 steps away the new Bob had 61 / 57 / 54 / 50 at home. In 43 of 48 Bobs his home rule speaks in 95% or more of the home rooms at all four times, and in them it sinks too (67 / 62 / 59 / 56). His senses stand still. So what still changes must be the home rule itself: he goes on reliving old days, and each one teaches the rule it belongs to. His memory holds 5,000 moments; the longer he is away, the fewer home days are left to teach it.
Here the home rule rests while he does not use it: old days are relived for the rule in use only. Nothing else is changed. On 24 setting Bobs resting did not clearly help after 6,000 steps (+0 [-11, 11]); at 20,000 it was never tried.
GUESSES (09:42, before the first life): exam at home after 6,000 / 20,000 away: 58 / 58 (look 28: 57 / 50). Rest minus no rest after 20,000: +8, above 0 with its whole interval (50%). It no longer sinks from 6,000 to 20,000 (60%)."""
import json
import sys
import numpy as np
import long_look as Q

WAY, born = "alone, clear, rest", Q.Q.born


def rests(way, seed):
    if way != WAY:
        return born(way, seed)
    E = Q.Q.E
    return E.bob(seed, "separate", head=E.CLEAR, fair=1, settle=1, glance=1, rest=1)


Q.Q.born = rests

if __name__ == "__main__":
    if sys.argv[1] == "run":
        Q.WAYS = (WAY,)
        Q.run(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    else:
        ok = lambda x: Q.H.show(Q.H.interval(x))
        D = {w: [json.loads(Q.file(w, s).read_text()) for s in Q.SEEDS] for w in ("alone, clear", WAY)}
        bal = lambda d, n: 100 * ((np.array(d["exams"][n])[:, 0] == 1).mean() - (np.array(d["exams"][n])[:, 0] == 0).mean())
        X = {n: [np.array([bal(d, n) for d in D[w]]) for w in D] for n in D[WAY][0]["exams"]}
        for i, q in ((0, "hunger: "), (1, "deaths: ")):
            X |= {q + n: [np.array([d["lived"][n][i] for d in D[w]], float) for w in D] for n in D[WAY][0]["lived"]}
        print(f"{'the same 48 old Bobs':44s}{'alone, clear':24s}{WAY:24s}rest - no rest")
        for n, (a, b) in X.items():
            print(f"{n:44s}{ok(a):24s}{ok(b):24s}{ok(b - a)}")
        for i, w in enumerate(D):
            print(f"{w:22s} exam at home, 20,000 minus 6,000 away: {ok(X['home, 20,000 away'][i] - X['home, 6,000 away'][i])}, minus 2,000 away: {ok(X['home, 20,000 away'][i] - X['home, 2,000 away'][i])}")
