"""V2-28b post-hoc (after the data; labelled as such): who takes the poison bites, the hunger reflex or the brain?
For saved brains, replays test lives (lands 910001-010, as the frozen test's first 10) and counts poison and safe
bites where the reflexes overrode the brain's choice. python posthoc_reflex.py -> posthoc_reflex.txt"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v228b  # noqa: F401,E402
import v228  # noqa: E402
from v228 import np, W, R3, w3m  # noqa: E402

rows = []
for arm in ("NOW-L", "MEM-L", "NOW-S", "MEM-S"):
    tot = {"p_reflex": 0, "p_brain": 0, "s_reflex": 0, "s_brain": 0}
    for seed in (1, 2, 3, 4):
        net = v228.load(arm, seed)
        v228.configure(arm, seed, bumps=False)
        for ls in range(910001, 910011):
            w = W.World(W.make_land(ls), R3.regrowth())
            rng, rfx = np.random.default_rng(ls), w3m.Reflex()
            while not w.done():
                a_net = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0]
                a = rfx.act(w, a_net)
                bp, bs = w.bites_p, w.bites_s
                w.step(a)
                who = "reflex" if a != a_net else "brain"
                tot["p_" + who] += w.bites_p - bp
                tot["s_" + who] += w.bites_s - bs
    p, s = tot["p_reflex"] + tot["p_brain"], tot["s_reflex"] + tot["s_brain"]
    rows.append(f"{arm}: poison bites {p}, by the reflex {tot['p_reflex']} ({tot['p_reflex'] / max(1, p):.2f}); "
                f"safe bites {s}, by the reflex {tot['s_reflex']} ({tot['s_reflex'] / max(1, s):.2f})")
    print(rows[-1], flush=True)
(HERE / "posthoc_reflex.txt").write_text("seeds 1-4, test lands 910001-010, learning off\n" + "\n".join(rows) + "\n")
