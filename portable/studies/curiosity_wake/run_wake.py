"""One Bob, one world, one version of "a curiosity that wakes up" (design/portable_brain/study_curiosity_wake_frozen.md).

  python run_wake.py --world new|same|snake --arm today|stale1000|stale300|surprise|random|<one of the three>_sham --seeds 810 811
         [--lives 5] [--out DIR] [--engine fast|python]      (the pilot: --arm stale --t 300, --arm surprise --q 5)

The rules live in portable/core/progress.py; the two shams are made here, outside the brain. A record-only plan wrapper asks, with
a copy of his random stream, what today's pull would have chosen at the same moment, and (Button World, food lamp on) what his own
scores put first with no pull at all. Saved per step: life, t, situation, action, today's choice, need, food lamp on, own first
choice (-1: not asked); per life: the outcomes. Finished runs are skipped."""
import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable import agent as agent_mod  # noqa: E402
from portable import checks  # noqa: E402
from portable.body import check_obs, felt  # noqa: E402
from portable.config import before_here as Config  # noqa: E402
from portable.core.progress import LearningProgress  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

OUT = Path("D:/mindlab/portable/output/curiosity_wake_test")
LIVES = {"new": 5, "same": 5, "snake": 40}
TEST_T = {"stale1000": 1000, "stale300": 300}  # the test's two speeds; the pilot's arm "stale" takes --t
BASE = ("today", "stale1000", "stale300", "surprise", "random")
_plan = agent_mod.plan


class StaleSham(LearningProgress):
    """STALE with the ages of the actions already tried in this situation dealt out at random, anew at every visit."""

    def region(self, z_slow):
        r = super().region(z_slow)
        tried = [a for a in range(self.n_actions) if (r, a) in self._tried_at]
        self._dealt = (r, dict(zip(tried, (int(x) for x in self.deal.permutation(tried)))))
        return r

    def age(self, region, a):
        r, dealt = self._dealt
        return super().age(region, dealt.get(a, a) if region == r else a)


class SurpriseSham(LearningProgress):
    """SURPRISE's bell at moments that have nothing to do with his errors, as often per step as SURPRISE rang with this seed."""

    def _surprised(self, key, n, e_action):
        return bool(self.deal.random() < self.rate)


def path(out, world, arm, seed):
    return Path(out) / f"{world}_{arm}_{seed}.npz"


def make_agent(arm, seed, body, t, q, out, world, engine):
    wake = {"today": "off"}.get(arm, "stale" if arm.startswith("stale") else "surprise")
    cfg = dataclasses.replace(Config(), lp_wake=wake, lp_stale_t=t, lp_alarm_q=q)
    ag = (FastAgent if engine == "fast" else agent_mod.Agent)(cfg, np.random.default_rng(seed))
    ag.attach(body)
    if arm.endswith("_sham"):
        b = ag._bundles[ag._attached_id]
        b.lp = (StaleSham if wake == "stale" else SurpriseSham)(cfg, body.n_actions, ag.rng)
        b.lp.deal = np.random.default_rng([seed, 1222])
        if arm == "surprise_sham":
            info = json.loads(str(np.load(path(out, world, "surprise", seed))["info"]))
            b.lp.rate = info["alarms"] / sum(x["steps"] for x in info["lives"])
    return ag


def recorder(ag, body, rec):
    lp, inner = ag._bundles[ag._attached_id].lp, ag._bundles[ag._attached_id].lp.region
    base, twin = getattr(ag, "plan_fn", _plan), np.random.default_rng(0)

    def region(z):
        rec["region"] = inner(z)
        return rec["region"]

    def plan(z, n, emb, mv, value, needs, lp_bonus, cfg, rng):
        state = rng.bit_generator.state
        chosen, calls = base(z, n, emb, mv, value, needs, lp_bonus, cfg, rng)
        r = rec["region"]

        def ask(pull):
            twin.bit_generator.state = state
            return int(base(z, n, emb, mv, value, needs, pull, cfg, twin)[0])

        same = all(lp.bonus(r, a) == lp.bonus_today(r, a) for a in range(n))
        rec["today"] = int(chosen) if same else ask(lambda a: lp.bonus_today(r, a))
        rec["lamp"] = int(body._lamps[body.enabling_lamp]) if isinstance(body, ButtonWorld) else -1
        rec["own"] = ask(lambda a: 0.0) if rec["lamp"] == 1 else -1
        return chosen, calls

    lp.region = region
    if isinstance(ag, FastAgent):
        ag.plan_fn = plan
    else:
        agent_mod.plan = plan


def run(world, arm, seed, t=300, q=3.0, lives=None, out=OUT, record=True, save=True, engine="fast", quiet=False):
    p, t = path(out, world, arm, seed), TEST_T.get(arm.removesuffix("_sham"), t)
    if save and p.exists():
        return None
    t0, body = time.time(), SnakeWorld(size=10, n_apples=2, life=600) if world == "snake" else ButtonWorld()
    ag, rec = None if arm == "random" else make_agent(arm, seed, body, t, q, out, world, engine), {}
    dice = np.random.default_rng([seed, 99])
    agent_mod.plan = _plan
    if ag and record:
        recorder(ag, body, rec)
    rows, done = [], []
    for k in range(lives or LIVES[world]):
        s = {"new": checks._life_seed(seed, k), "same": checks._life_seed(seed, 0), "snake": seed * 100 + k}[world]
        obs, n, meals, first, bad = check_obs(body.reset(s), body), 0, 0, None, 0.0
        while True:
            a = ag.act(obs) if ag else int(dice.integers(body.n_actions))
            nxt = check_obs(body.step(a), body)
            if ag:
                ag.learn(obs, a, nxt)
            n += 1
            if nxt.needs[0] < obs.needs[0] - 1e-12:
                meals += 1
                first = first or n
            bad += felt(nxt.needs)
            if ag and record:
                rows.append((k, n, rec["region"], a, rec["today"], float(obs.needs[0]), rec["lamp"], rec["own"]))
            obs = nxt
            if obs.done:
                break
        d = {"steps": n, "survived": bool(obs.needs[0] < 1 - 1e-9) if world != "snake" else body.death_reason is None,
             "meals": meals, "first_meal": first, "felt_mean": bad / n}
        d |= {"apples": int(body.apples_eaten), "death": body.death_reason} if world == "snake" else {"roles": list(body.roles)}
        done.append(d)
    agent_mod.plan = _plan
    info = {"world": world, "arm": arm, "seed": seed, "t": t, "q": q, "engine": engine, "lives": done, "seconds": round(time.time() - t0),
            "alarms": ag._bundles[ag._attached_id].lp.n_alarms if ag else 0,
            "max_felt": ag._bundles[ag._attached_id].lp.max_felt if ag else 0.0}
    if save:
        Path(out).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p, rows=np.array(rows, dtype=np.float32), info=json.dumps(info))
        if not quiet:  # the frozen test prints no outcomes while it runs
            print(world, arm, seed, "T", t, "q", q, [(x["steps"], x["meals"]) for x in done[:5]], "alarms", info["alarms"], info["seconds"],
                  "s", flush=True)
    return info, rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", required=True, choices=tuple(LIVES))
    ap.add_argument("--arm", required=True, choices=BASE + ("stale1000_sham", "stale300_sham", "surprise_sham", "stale", "stale_sham"))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--t", type=int, default=300)
    ap.add_argument("--q", type=float, default=3.0)
    ap.add_argument("--lives", type=int)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--engine", choices=("fast", "python"), default="fast")
    a = ap.parse_args()
    for s in a.seeds:
        run(a.world, a.arm, s, a.t, a.q, a.lives, a.out, engine=a.engine)
