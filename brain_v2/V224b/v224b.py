"""V2-24b: Bob against an off-the-shelf library agent (questions.md, V224b-frozen).

The rival: sb3-contrib RecurrentPPO("MlpLstmPolicy") with every library default (gamma 0.99; the secondary arm changes
only gamma to 0.995). It lives in V2-24's world (`v224.Env`: the C++ engine, Bob's reflexes and drive reward) wrapped as
a Gymnasium environment; one episode = one life; the observation is V2-24's, flattened (6 x 15 x 15 map + 4 levels).
  python v224b.py job SEED GAMMA       home (to Bob's criterion, at most 10M), W and U (1M, to 5M by V2-24's plateau
                                       rule), tests (V2-24's) -> output/
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V224"))
import v224  # noqa: E402  (V2-24's world, levels, tests; it sets torch to one thread)
from v224 import np, torch, v215, W, levels, E_SET, D_MAX, FRESH, HOME_LANDS  # noqa: E402
import os  # noqa: E402
if os.environ.get("V224B_THREADS"):          # amendment A1c: more torch threads per job on the clouds (speed only)
    torch.set_num_threads(int(os.environ["V224B_THREADS"]))
import gymnasium as gym  # noqa: E402
from sb3_contrib import RecurrentPPO  # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback  # noqa: E402

OUT = HERE / "output"
N = 15
OBS = 6 * N * N + 4
N_PARAMS = 3_342_982
DEFAULTS = {"learning_rate": 0.0003, "n_steps": 128, "batch_size": 128, "n_epochs": 10, "gamma": 0.99,
            "gae_lambda": 0.95, "ent_coef": 0.0, "vf_coef": 0.5, "max_grad_norm": 0.5}
SAVE = 100_000          # amendment A1 (A1b: 500,000 -> 100,000 after a second power cut): a safety copy of the home phase


def machine():
    return v224.HOST


# ---------------------------------------------------------------- the world as a Gymnasium environment
class BobEnv(gym.Env):
    """One episode = one life of Bob's world (home, W or U) on the phase's lands; the reflexes act after the agent's
    choice; reward = 10 x the fall in the drive + 0.05 x curiosity (the drive is 2 at death), as V2-24. The end of life
    (death or step 3,000) is `terminated`: a true end, valued 0 as by Bob and V2-24's agents."""
    metadata = {"render_modes": []}

    def __init__(self, world, seed, base):
        self.observation_space = gym.spaces.Box(0.0, 1.0, (OBS,), np.float32)
        self.action_space = gym.spaces.Discrete(5)
        self.env, self.world, self.seed_, self.base = v224.Env(), world, seed, base
        self.life, self.steps, self.overrides, self.onsetE, self.deaths = 0, 0, 0, [], 0

    def _obs(self):
        return np.concatenate([self.env.obs().reshape(-1), levels(self.env, self.env.s())]).astype(np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.life += 1
        self.pw = self.env.start(self.base + self.life, self.world, self.seed_)
        return self._obs(), {}

    def step(self, action):
        e = self.env
        if e.t() + 1 in self.pw.wins:
            self.onsetE.append(e.E())
        d0 = e.drive()
        a, cur, ate = e.step(int(action))
        d1 = D_MAX if e.dead() else e.drive()
        self.steps += 1
        self.overrides += int(a != int(action))
        done = e.done()
        self.deaths += int(done and e.dead())
        return self._obs(), float(10.0 * (d0 - d1) + 0.05 * cur), bool(done), False, {"executed": a}


class Watch(BaseCallback):
    """Reads the library's own training numbers (no effect on learning): the policy entropy after each update."""

    def __init__(self):
        super().__init__()
        self.ent = []

    def _on_rollout_start(self):
        v = self.model.logger.name_to_value.get("train/entropy_loss")
        if v is not None:
            self.ent.append(-float(v))

    def _on_step(self):
        return True


# ---------------------------------------------------------------- the trained policy as V2-24's test agent
class Rival:
    """V2-24's test interface (h0, step) around the library policy, so v224.test_life runs it unchanged: the same
    lands, the same action generator (default_rng(land)), the LSTM state zero at the start of every life."""

    def __init__(self, model):
        self.p = model.policy
        self.p.set_training_mode(False)

    def h0(self):
        z = torch.zeros(1, 1, self.p.lstm_actor.hidden_size)
        return (z, z.clone())

    def step(self, m, lv, h):
        obs = torch.cat([m.reshape(1, -1), lv.reshape(1, -1)], 1).float()
        with torch.no_grad():
            dist, h2 = self.p.get_distribution(obs, h, torch.zeros(1))
        return dist.distribution.logits, None, [h2]


def home_survival(model):
    return v224.home_survival(Rival(model), v224.Env(), 0)


def arm(g):
    return f"LIB-{g}"


def make(env, g, seed):
    kw = {} if float(g) == 0.99 else {"gamma": float(g)}               # the secondary arm changes only gamma
    return RecurrentPPO("MlpLstmPolicy", env, verbose=0, seed=seed, **kw)


# ---------------------------------------------------------------- phases
def home(seed, g, first=4_000_000, step=1_000_000, last=10_000_000, lands=None):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{arm(g)}_home_{seed}.zip"
    if path.exists():
        return
    torch.manual_seed(3000 + seed)
    env = BobEnv("home", seed, HOME_LANDS + 100_000 * seed)
    model = make(env, g, 3000 + seed)
    w = Watch()
    log, t0, target = [], time.time(), first
    # amendment A1: a safety copy every SAVE steps in two alternating slots (brain + notes, matched by step count);
    # after a crash the job goes on from the newest matching copy (a new life on the next land)
    def slot(i):
        return OUT / f"{arm(g)}_home_{seed}_part{i}.zip", OUT / f"{arm(g)}_home_{seed}_part{i}.json"
    resumed, best = [], None
    for i in (0, 1):
        z, j = slot(i)
        if z.exists() and j.exists():
            st, m = json.loads(j.read_text()), RecurrentPPO.load(z, env=env)
            if m.num_timesteps == st["steps"] and (best is None or st["steps"] > best[0]["steps"]):
                best = (st, m)
    if best is not None:
        st, model = best
        env.life, w.ent, log, target, resumed = st["life"], st["entropy"], st["log"], st["target"], st["resumed"]
        env.deaths, env.steps, env.overrides = st["deaths"], st["env_steps"], st["overrides"]
        resumed.append({"steps": int(model.num_timesteps), "at": time.strftime("%Y-%m-%d %H:%M:%S")})
        print(json.dumps({"resumed_at": int(model.num_timesteps)}), flush=True)
    fresh0 = v224.FRESH
    if lands is not None:
        v224.FRESH = lands

    def learn_to(n):
        while model.num_timesteps < n:
            model.learn(min(n, (model.num_timesteps // SAVE + 1) * SAVE) - model.num_timesteps, callback=w,
                        reset_num_timesteps=False)
            z, j = slot(model.num_timesteps // SAVE % 2)
            model.save(z)
            j.write_text(json.dumps({"steps": int(model.num_timesteps), "life": env.life, "deaths": env.deaths,
                                     "env_steps": env.steps, "overrides": env.overrides, "entropy": w.ent,
                                     "log": log, "target": target, "resumed": resumed}))
            print(json.dumps({"steps": int(model.num_timesteps), "seconds": round(time.time() - t0)}), flush=True)
    try:
        while True:
            learn_to(target)
            surv, mE = home_survival(model)
            log.append({"steps": int(model.num_timesteps), "home_survival": surv, "meanE": mE, "lives": env.life,
                        "deaths": env.deaths, "override_rate": env.overrides / max(1, env.steps),
                        "entropy": float(np.mean(w.ent[-50:])) if w.ent else None,
                        "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
            if surv >= 0.9 or target >= last:
                break
            target += step
    finally:
        v224.FRESH = fresh0
    model.save(path)
    (OUT / f"{arm(g)}_home_{seed}.json").write_text(json.dumps({"log": log, "reached": surv >= 0.9, "machine": machine(),
                                                                "entropy": w.ent, "resumed": resumed}))


def season(seed, g, world, step=1_000_000, last=5_000_000):
    tag = f"{arm(g)}-{world}"
    if (OUT / f"{tag}_{seed}_done.json").exists():
        return
    torch.manual_seed(4000 + seed)
    env = BobEnv(world, seed, v215.TRAIN_LIVES + 1000 * seed)
    model = RecurrentPPO.load(OUT / f"{arm(g)}_home_{seed}.zip", env=env)
    model.set_random_seed(4000 + seed)
    w = Watch()
    log, t0, prev, target, first = [], time.time(), None, step, True
    while True:
        model.learn(target - (model.num_timesteps if not first else 0), callback=w, reset_num_timesteps=first)
        first = False
        recent = env.onsetE[(log[-1]["n_onset"] if log else 0):]
        mo = float(np.mean(recent)) if recent else float("nan")
        log.append({"steps": int(model.num_timesteps), "lives": env.life, "deaths": env.deaths, "onsetE_last": mo,
                    "n_onset": len(env.onsetE), "override_rate": env.overrides / max(1, env.steps),
                    "entropy": float(np.mean(w.ent[-50:])) if w.ent else None, "seconds": round(time.time() - t0)})
        print(json.dumps(log[-1]), flush=True)
        model.save(OUT / f"{tag}_{seed}_{target // step}M.zip")
        (OUT / f"{tag}_{seed}.json").write_text(json.dumps({"log": log, "machine": machine()}))
        plateau = prev is not None and np.isfinite(mo) and np.isfinite(prev) and abs(mo - prev) < 0.02 * abs(prev)
        if target >= last or (target >= 2 * step and plateau):
            break
        prev = mo
        target += step
    (OUT / f"{tag}_{seed}_done.json").write_text(json.dumps({"final": target // step}))


def load(brain, seed):
    """brain: 'LIB-0.99-HOME' or e.g. 'LIB-0.99-W@1M'."""
    if brain.endswith("-HOME"):
        return RecurrentPPO.load(OUT / f"{brain[:-5]}_home_{seed}.zip")
    tag, b = brain.split("@")
    return RecurrentPPO.load(OUT / f"{tag}_{seed}_{b}.zip")


def test(brain, seed, cond, lands=None):
    rival = Rival(load(brain, seed))
    env = v224.Env()
    lands = lands or (v215.TEST_U if cond == "U" else v215.TEST_W)
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{cond}_{brain}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in lands:
            if ls in done:
                continue
            m = v224.test_life(rival, env, ls, cond, seed)
            m.update({"brain": brain, "seed": seed, "cond": cond, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("test", cond, brain, seed, flush=True)


def job(seed, g):
    home(seed, g)
    for c in ("W", "U", "AO", "WO"):
        test(f"{arm(g)}-HOME", seed, c)
    for world in ("W", "U"):
        tag = f"{arm(g)}-{world}"
        season(seed, g, world)
        fb = [json.loads((OUT / f"{tag}_{seed}_done.json").read_text())["final"]]
        conds = ("U",) if world == "U" else ("W", "AO", "WO")
        for b in sorted({1, fb[-1]}):
            for c in conds:
                test(f"{tag}@{b}M", seed, c)
    print("job done", seed, g, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(int(a[2]), a[3])
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4])
