"""Plan reuse: training with reuse on = off, bit for bit, for several arms; and the time each takes."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "brain_v2" / "V230"))
import v230
from v230 import v229, v228, W, np
from v229 import R3, adultcore

def train(arm, seed, steps, reuse):
    net = v228.home_brain(seed)
    v229.configure(arm, seed, bumps=True)
    A = v229.new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    A.set_reuse(reuse)
    total, life, t0 = 0, 0, time.time()
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth())
        A.start(pw, sick_on=True); A.run(); total = int(A.get()[0])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]), life, time.time() - t0

steps = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
ok = True
for arm, seed in (("HAZ-L", 1), ("BLAME-L", 2), ("RAND-S", 3), ("OLD-L", 4), ("MEM-S", 5), ("HAZF-L", 6)):
    a, la, ta = train(arm, seed, steps, False)
    b, lb, tb = train(arm, seed, steps, True)
    same = np.array_equal(a, b) and la == lb
    ok &= same
    print(f"{arm} seed {seed}: identical {same}, lives {la}/{lb}, time off {ta:.1f}s on {tb:.1f}s ({ta / tb:.2f}x)", flush=True)
print("ALL IDENTICAL" if ok else "DIFFERENT")
