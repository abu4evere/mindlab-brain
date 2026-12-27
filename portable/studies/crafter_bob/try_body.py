"""The body alone, no Bob: is what he feels what the game shows?   python try_body.py"""
import sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import crafter_body as B
from portable.body import check_obs

w, d = B.CrafterBody(), np.random.default_rng(0)
print("senses", w.n_senses, "moves", w.n_actions, "things", B.THINGS)
t, n, lens, got, seen = time.time(), 0, [], [], np.zeros(w.n_senses, bool)
for s in range(60):
    o, k = check_obs(w.reset(s), w), 0
    while not o.done:
        o, k = check_obs(w.step(int(d.integers(17))), w), k + 1
        seen |= o.senses != 0
        # against the game's own map: every line of sight, walked again another way
        if k % 50 == 0:
            m = B.crafter.engine.SemanticView(w.env._world, [B.objects.Player, B.objects.Cow, B.objects.Zombie, B.objects.Skeleton, B.objects.Arrow, B.objects.Plant])()
            names = ["none", *B.constants.materials, "player", "cow", "zombie", "skeleton", "arrow", "plant"]
            px, py = w.p.pos
            for q, (dx, dy) in enumerate(B.LINES):
                row, hit = o.senses[16 * q:16 * q + 16], None
                for r in range(1, (3 if dy else 4) + 1):
                    x, y = px + r * dx, py + r * dy
                    what = names[m[x, y]] if 0 <= x < 64 and 0 <= y < 64 else "end of the world"
                    if what not in B.GROUND:
                        hit = (what, 1 / r)
                        break
                mine = [(B.KINDS[i].replace("ripe ", ""), row[i]) for i in np.flatnonzero(row)]
                assert mine == ([hit] if hit else []), (mine, hit)
    if w.why == "dead":
        assert (o.needs == 1).all()
    lens.append(k); got.append(w.achieved()); n += k
g = np.mean(got, 0)
print(f"60 random lives, {n} steps, {1e6 * (time.time() - t) / n:.0f} us a step; a life {np.mean(lens):.0f} steps; score {100 * 0 + np.exp(np.log(1 + 100 * g).mean()) - 1:.2f}% (published for random moves 1.6%, ours in CX1 1.54%)")
print({a: round(100 * v) for a, v in zip(B.ACHIEVEMENTS, g) if v})
print("numbers that never moved:", int((~seen).sum()), "of", w.n_senses)
