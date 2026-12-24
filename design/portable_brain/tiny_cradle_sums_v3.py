"""Paper sums for photo_tiny_cradle_draft_v3.md, still no Bob: how to count the right food, and how sure 48 Bobs can make us.
python tiny_cradle_sums_v3.py"""
import numpy as np
from tiny_cradle_sums import House, player

def exam(kind, slip, look, rooms, seed):
    """One player, one exam: per room (first bite right 1 / wrong 0 / none nan, right food, wrong food, steps). slip = share of moves made at random."""
    out = []
    for k in rooms:
        g = np.random.default_rng([k, seed]); w = House(look); w.reset(k); end, first = False, np.nan
        while not end:
            _, end = w.step(player("random" if g.random() < slip else kind, w, g))
            if np.isnan(first) and w.right + w.wrong: first = float(w.right > 0)
        out.append((first, w.right, w.wrong, w.t))
    return np.array(out, float)

rooms = range(20000, 20040)
print("one player each, 40 rooms in both houses: first bite right | all bites right (pooled) | right food per room | steps | rooms without a bite")
E = {}
for kind in ("knows", "wrong", "any", "random"):
    for slip in (0, .2, .5):
        if kind == "random" and slip: continue
        e = np.concatenate([exam(kind, slip, look, rooms, s) for look in (0, 1) for s in range(2)]); E[kind, slip] = e
        print(f"  {kind:6s} slips {slip:.1f}: {100*np.nanmean(e[:,0]):4.0f}% | {100*e[:,1].sum()/e[:,1:3].sum():4.0f}% | {e[:,1].mean():5.1f} | {e[:,3].mean():4.0f} | {int(np.isnan(e[:,0]).sum())} of {len(e)}")
a, b = E["knows", .2], E["wrong", .2]; m = np.concatenate([a, b])
print(f"half of the Bobs know the house, half use the other rule (slips 0.2): first bite {100*np.nanmean(m[:,0]):.0f}% right, all bites pooled {100*m[:,1].sum()/m[:,1:3].sum():.0f}% right")

g = np.random.default_rng(0)
def answer(loss, few, n_rooms=40, n=48, draws=500):
    """few = False: every Bob loses the same. few = True: some Bobs lose 40 points and the others nothing. The average true loss is `loss` in both."""
    before = g.uniform(.8, .96, n); after = before - (.4 * (g.random(n) < loss / .4) if few else loss)
    d = g.binomial(n_rooms, after) / n_rooms - g.binomial(n_rooms, before) / n_rooms
    lo, hi = np.percentile(d[g.integers(n, size=(draws, n))].mean(1), (2.5, 97.5)); av = d.mean()
    return "forgets" if hi < 0 and av <= -.10 else "fades a little" if hi < 0 else "remembers" if lo > -.10 else "unclear"
print("how often each answer comes out: 48 made-up Bobs, 40 rooms, 1,000 studies each")
for few in (False, True):
    for loss in (0, .05, .10, .15, .20):
        r = [answer(loss, few) for _ in range(1000)]
        print(f"  {'some Bobs lose 40 points' if few else 'all lose the same':24s} average true loss {100*loss:2.0f}: " + ", ".join(f"{k} {100*r.count(k)/1000:.0f}%" for k in ("forgets", "fades a little", "remembers", "unclear")))
