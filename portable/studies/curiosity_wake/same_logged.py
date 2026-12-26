"""Control for precheck.py: the same buttons in every life, with his errors logged (read-only; Bob is untouched). Does a new
life alone look like a changed world to him? Life 1 must equal the saved v11-real run. python same_logged.py 400 401 ..."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable import checks
from portable.agent import Agent
from portable.body import check_obs
from portable.config import before_here as Config
from portable.worlds.buttons import ButtonWorld
OUT = Path("D:/mindlab/portable/output/curiosity_wake"); OUT.mkdir(parents=True, exist_ok=True)
for seed in map(int, sys.argv[1:]):
    t0 = time.time(); agent, body = Agent(Config(), np.random.default_rng(seed)), ButtonWorld(); agent.attach(body)
    lp = agent._bundles[0].lp; rows, lives, now = [], [], [0, 0]; real = lp.observe
    def observe(region, a, ea, eb):
        sig = real(region, a, ea, eb); rows.append([now[0], now[1], int(region), int(a), round(float(ea), 6), round(float(sig), 6)]); return sig
    lp.observe = observe
    for k in range(3):
        obs = check_obs(body.reset(checks._life_seed(seed, 0)), body); now[:] = [k, 0]
        while True:
            a = agent.act(obs); obs2 = check_obs(body.step(a), body); now[1] += 1
            agent.learn(obs, a, obs2); obs = obs2
            if obs2.done: break
        lives.append({"steps": now[1], "survived": bool(obs.needs[0] < 1 - 1e-9)})
    (OUT / f"same_{seed}.json").write_text(json.dumps({"seed": seed, "cols": ["life", "t", "situation", "a", "e_action", "lp_sig"], "rows": rows, "lives": lives}))
    print(seed, lives, round(time.time() - t0), "s", flush=True)
