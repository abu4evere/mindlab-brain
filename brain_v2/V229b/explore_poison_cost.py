"""V2-29b, after the data (exploratory, labelled as such; not a test): does the poison cost Bob enough to matter?
Uses only existing test files (V2-29b MEM and HAZ, no felt cost). A poison bite is +30 now and -50 at bite + D
(V2-28b: H = 50), a net loss of 20; any other meal is +30.  python explore_poison_cost.py"""
import json
from pathlib import Path
import numpy as np

T = Path(__file__).parent / "output" / "test"
rng = np.random.default_rng(0)


def boot(x):
    x = np.asarray(x, float)
    m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return f"{x.mean():+.3f} [{np.percentile(m, 2.5):+.3f}, {np.percentile(m, 97.5):+.3f}]"


for D in "SL":
    for arm in ("MEM", "HAZ"):
        lives = [(s, l) for s in range(1, 17) for l in json.loads((T / f"{arm}-{D}_{s}.json").read_text())["lives"]]
        surv = np.array([l["survived"] for _, l in lives])
        pr = np.array([1000 * l["bites_p"] / l["t"] for _, l in lives])
        # 1. energy budget: share of all meal energy that the poison takes back
        gain = np.array([30 * l["meals"] for _, l in lives]); loss = np.array([50 * l["bites_p"] for _, l in lives])
        # 2. within each brain: poison rate in lives that died minus lives that survived (brains with both kinds)
        d = []
        for s in range(1, 17):
            a = np.array([1000 * l["bites_p"] / l["t"] for ss, l in lives if ss == s and l["survived"] == 0])
            b = np.array([1000 * l["bites_p"] / l["t"] for ss, l in lives if ss == s and l["survived"] == 1])
            if len(a) and len(b):
                d.append(a.mean() - b.mean())
        # 3. survival by poison rate (thirds over all lives)
        q = np.quantile(pr, [1 / 3, 2 / 3])
        thirds = [surv[pr <= q[0]].mean(), surv[(pr > q[0]) & (pr <= q[1])].mean(), surv[pr > q[1]].mean()]
        # 4. what skipping every poison bite would have given back, in energy per 1,000 steps (ignoring time spent)
        back = np.array([1000 * 20 * l["bites_p"] / l["t"] for _, l in lives])
        print(f"{arm}-{D}: survival {surv.mean():.3f}; deaths {int((surv == 0).sum())}/{len(surv)}; "
              f"poison takes back {loss.sum() / gain.sum():.1%} of meal energy (net loss {20 * loss.sum() / 50 / gain.sum():.1%}); "
              f"skipping all poison = +{back.mean():.0f} energy per 1,000 steps")
        print(f"   poison/1000 died - survived, within brain ({len(d)} brains with both): {boot(d)}")
        print(f"   survival by poison-rate thirds (low / mid / high): " + " / ".join(f"{x:.3f}" for x in thirds)
              + f"  (cut points {q[0]:.1f}, {q[1]:.1f})")
