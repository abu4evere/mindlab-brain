import sys, json
sys.path.insert(0, "D:/mindlab/brain_v2/V232")
import v232
from v232 import v229, v228, v230d, W, np, adultcore
dl = "S"; arm = f"PAIRWATCH-{dl}"
v232.configure(arm, 17, False)
pi = json.loads((v232.V230D_ADULT / f"trainlog_WARY-{dl}_1.json").read_text())["pi_final"]
mk = lambda: v232.new_bob(v229.c228.load(v232.V230D_ADULT / f"WARY-{dl}_1.npz"), arm, 17, np.random.default_rng(0), 0, False, pi)
lands = list(range(970001, 970021))
# single Bob (no partner) on the same lands
S = mk(); single = []
for ls in lands:
    S.start(W.World(W.make_land(ls), v228.R3.regrowth()), sick_on=True); S.set_rng(np.random.default_rng(ls))
    r = S.test_life(); r.update(S.v230e_stats()[0]); single.append(r)
A, B = mk(), mk()
pl = v232.test_pair(A, B, "WATCH", 17, lands, 17)
pair = [x[b] for x in pl for b in "AB"]
for name, L in (("single", single), ("pair", pair)):
    print(name, "survival", np.mean([x["survived"] for x in L]), "starve", sum(x["death_starve"] for x in L), "poison deaths",
          sum(x["death_by_poison"] for x in L), "meals/1000", 1000*sum(x["meals"] for x in L)/sum(x["t"] for x in L),
          "mean t", np.mean([x["t"] for x in L]), "low steps share", sum(x["low_steps"] for x in L)/sum(x["t"] for x in L))
