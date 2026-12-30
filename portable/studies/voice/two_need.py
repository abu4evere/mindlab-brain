"""Would a voice pay at all? Two walkers written by us, one hard fruit that opens only for two; no Bob, no brain. (design/portable_brain/voice_v1.md, to come; the creator, 30 December 2026: "yes build the voice copy after smell test, ask council first")
  python two_need.py size reach [rooms]
A room with two bodies and one hard fruit. Closed it can be noticed only from `reach` cells away (0: everywhere, as smells are now). Both must push it at the same time for 3 steps, then both have a meal and the next one lies somewhere else. A body can always tell where the other one is, by his smell, but not what he has found.
What they do:   apart      both search; who finds it pushes and waits there as long as he likes (`patience`), then searches again
                together   one searches, the other always goes to him (a body smells): no voice needed
                stands     both search; who finds it waits there; the other goes to a body that has not moved for 5 steps: no voice needed
                call       both search; who finds it calls and waits; who hears a call goes there. A call costs its step (he does not push in it): every third step, while nobody is near
                noise      as `call`, but he calls at any moment by dice, as often as `call` does; who hears it goes there
Counted: meals each in 1,000 steps."""
import sys
import time

import numpy as np

STEPS, KINDS = 20_000, ("apart", "together", "stands", "call", "noise")


def room(kind, size, reach, seed, patience, rate=0.0):
    d = np.random.default_rng([seed, 71])
    any_ = lambda: d.integers(size, size=2)
    at, goal, wait, still, fruit = [any_(), any_()], [any_(), any_()], [0, 0], [0, 0], any_()
    push, meals, calls, to = 0, 0, 0, [None, None]                          # `to`: where he heard a call
    for t in range(STEPS):
        knows = [reach == 0 or np.abs(at[i] - fruit).max() <= reach for i in (0, 1)]
        pushing, called = [False, False], [False, False]
        for i in (0, 1):
            o, aim = 1 - i, None
            if knows[i] and wait[i] < patience:
                aim = fruit
                if np.abs(at[i] - fruit).sum() <= 1:
                    wait[i] += 1
                    if kind == "call" and wait[i] % 3 == 1 and np.abs(at[o] - fruit).max() > 2:
                        called[i] = True
                    else:
                        pushing[i] = True
            elif to[i] is not None:
                aim = to[i]
                if np.abs(at[i] - to[i]).sum() <= 1:
                    to[i] = None
            elif kind == "together" and i == 1:
                aim = at[0]
            elif kind == "stands" and still[o] >= 5:
                aim = at[o]
                if np.abs(at[i] - at[o]).sum() <= 2:                        # he is there and there is nothing: on with the search
                    still[o], aim = -30, None
            if kind == "noise" and d.random() < rate:
                called[i], pushing[i] = True, False
            if called[i]:
                calls += 1
            if pushing[i] or called[i]:
                still[i] += 1
                continue
            if aim is None:
                if np.abs(at[i] - goal[i]).sum() == 0:
                    goal[i] = any_()
                    wait[i] = 0
                aim = goal[i]
            v = aim - at[i]
            still[i] += 1
            if np.abs(v).sum() > (0 if aim is goal[i] or aim is to[i] else 1):
                k = int(d.integers(2)) if v[0] and v[1] else int(v[0] == 0)
                at[i] = at[i].copy()
                at[i][k] += np.sign(v[k])
                still[i] = 0
        for i in (0, 1):
            if called[i]:
                to[1 - i] = at[i].copy()
        push = push + 1 if all(pushing) else max(0, push - 1)
        if push >= 3:
            meals, push, fruit, wait, to, still = meals + 1, 0, any_(), [0, 0], [None, None], [0, 0]
    return 1000 * meals / STEPS, calls / STEPS / 2


if __name__ == "__main__":
    size, reach, n, t0 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6, time.time()
    out, best = {}, {}
    for kind in ("apart", "together", "stands", "call"):
        for patience in (15, 60, 240):
            r = np.array([room(kind, size, reach, s, patience) for s in range(n)])
            if kind not in out or r[:, 0].mean() > out[kind][:, 0].mean():
                out[kind], best[kind] = r, patience
    out["noise"], best["noise"] = np.array([room("noise", size, reach, s, best["call"], out["call"][s, 1]) for s in range(n)]), best["call"]
    print(f"room {size} x {size}, noticed from {reach or 'everywhere'}: meals each in 1,000 steps (best patience)   " + "   ".join(f"{k} {out[k][:, 0].mean():.1f} ({best[k]})" for k in KINDS) + f"   calls {100 * out['call'][:, 1].mean():.1f} of 100 steps   call minus the best silent one {(out['call'][:, 0] - max((out[k] for k in KINDS[:3]), key=lambda r: r[:, 0].mean())[:, 0]).mean():+.1f}   {time.time() - t0:.0f} s")
