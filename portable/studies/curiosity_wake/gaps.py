"""How strong must a pull be to move Bob off what he repeats? (council round 1, Gemini's doubt about T). Read-only rerun of saved
runs: at every step, each button's planner score without the pull, today's pull, and the steps since that button was last tried in
this situation. python gaps.py new|same seed ...   (new = v11-real, same = same_logged.py; the rerun must match them)"""
import inspect, json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable import agent as agent_mod, checks
from portable.body import check_obs
from portable.config import before_here as Config
from portable.core import imagine
from portable.worlds.buttons import ButtonWorld
LAST = {}
src = inspect.getsource(imagine.plan); assert src.count("    return chosen, calls") == 1
imagine.LAST = LAST; exec(src.replace("    return chosen, calls", "    LAST.clear(); LAST.update(best_score)\n    return chosen, calls"), imagine.__dict__)
agent_mod.plan = imagine.plan
OUT = Path("D:/mindlab/portable/output/curiosity_wake")
kind = sys.argv[1]
for seed in map(int, sys.argv[2:]):
    t0 = time.time(); ag, body = agent_mod.Agent(Config(), np.random.default_rng(seed)), ButtonWorld(); ag.attach(body)
    lp, last, step, R, lives = ag._bundles[0].lp, {}, 0, [], []
    for k in range(5 if kind == "new" else 3):
        obs, t = check_obs(body.reset(checks._life_seed(seed, k if kind == "new" else 0)), body), 0
        while True:
            a = ag.act(obs); r = ag.region
            pull = [lp.bonus(r, b) for b in range(5)]; age = [step - last.get((r, b), -10**6) for b in range(5)]
            R.append([k, t + 1, r, a, float(obs.needs[0]), lp.max_felt, *(LAST[b] - pull[b] for b in range(5)), *pull, *age])
            last[(r, a)] = step; step += 1; t += 1
            obs2 = check_obs(body.step(a), body); ag.learn(obs, a, obs2); obs = obs2
            if obs2.done: break
        lives.append([t, bool(obs.needs[0] < 1 - 1e-9)])
    P = Path("D:/mindlab/portable/output/curiosity_v12_check") / f"v11-real_{seed}.json" if kind == "new" else OUT / f"same_{seed}.json"
    match = [[l["steps"], l["survived"]] for l in json.loads(P.read_text())["lives"]] == lives
    np.savez_compressed(OUT / f"gaps_{kind}_{seed}.npz", R=np.array(R), lives=np.array(lives))
    print(kind, seed, "match", match, lives, round(time.time() - t0), "s", flush=True)
