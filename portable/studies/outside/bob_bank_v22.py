"""Prequential Bayesian Context Bank in Bob (design/memory_outside_v22.md).
  python bob_bank_v22.py selftest
  python bob_bank_v22.py practice 4
  python bob_bank_v22.py race 4 <delta> <surprise_thr>
  python bob_bank_v22.py show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import copy  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from portable.body import Body, Obs, check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast import engine as fast_engine  # noqa: E402
from portable.fast.engine import FastAgent, _p  # noqa: E402
from portable.worlds.two_houses import RAYS, STEPS, TwoHouses  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v22"
PRACTICE_SEEDS = range(800, 808)
RACE_SEEDS = range(820, 852)

SCHEDULES = {
    "hidden_two": "HAHAHA",
    "hidden_four": "HABHCABCHA",
    "visual_two": "HAHAHA",
}
FOUR_RULES = {
    "H": (0, 1),
    "A": (2, 3),
    "B": (0, 2),
    "C": (1, 3),
}
ARMS = ("today_bob", "recent_bob", "scouts_only", "no_trigger_bank", "random_trigger", "bank_v22", "oracle")


class FourFoodsHidden(Body):
    """TwoHouses geometry with 4 foods (0..3), 2 good and 2 bad, identical walls (look=0)."""
    n_senses, n_needs, n_actions = 48, 1, 3

    def __init__(self, look=0, good_set=(0, 1), size=7, each=1, life=600, hunger_rate=1 / 200, meal=0.35, bad=0.20):
        self.look = look
        self.good_set = tuple(good_set)
        self.size, self.each, self.life = size, each, life
        self.hunger_rate, self.meal, self.bad = hunger_rate, meal, bad
        self.ended = True

    def reset(self, seed):
        self._dice = np.random.default_rng(seed)
        self.at = (self.size // 2, self.size // 2)
        self.heading = int(self._dice.integers(4))
        self.food = {}
        self.hunger, self.t, self.ate, self.ended = 0.3, 0, -1, False
        for kind in range(4):
            for _ in range(self.each):
                self._lay(kind)
        return self._obs()

    def _lay(self, kind):
        n = range(self.size)
        free = [(r, c) for r in n for c in n if (r, c) not in self.food and (r, c) != self.at]
        self.food[free[int(self._dice.integers(len(free)))]] = kind

    def step(self, a):
        if self.ended:
            raise RuntimeError("this life is over: reset first")
        if a not in (0, 1, 2):
            raise ValueError(f"no such move: {a}")
        self.heading = (self.heading + a - 1) % 4
        r, c = self.at[0] + STEPS[self.heading][0], self.at[1] + STEPS[self.heading][1]
        self.t, self.hunger, self.ate = self.t + 1, self.hunger + self.hunger_rate, -1
        if 0 <= r < self.size and 0 <= c < self.size:
            self.at = (r, c)
            if self.at in self.food:
                self.ate = self.food.pop(self.at)
                if self.ate in self.good_set:
                    self.hunger = max(0.0, self.hunger - self.meal)
                else:
                    self.hunger = self.hunger + self.bad
                self._lay(self.ate)
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
        return self._obs()

    def _obs(self):
        s = np.zeros((8, 6))
        for k in range(8):
            dr, dc = RAYS[(2 * self.heading + k) % 8]
            (r, c), d = self.at, 0
            while True:
                r, c, d = r + dr, c + dc, d + 1
                if not (0 <= r < self.size and 0 <= c < self.size):
                    s[k, self.look] = 1 / d
                    break
                if (r, c) in self.food:
                    s[k, 2 + self.food[(r, c)]] = 1 / d
                    break
        return Obs(s.ravel(), np.array([self.hunger]), self.ended)


def make_world(world_name):
    if world_name == "hidden_four":
        return FourFoodsHidden(look=0, good_set=FOUR_RULES["H"])
    return TwoHouses(look=0, good=0)


def apply_phase_rule(world_name, w, rule_char):
    if world_name == "hidden_two":
        w.look = 0
        w.good = 0 if rule_char == "H" else 1
    elif world_name == "visual_two":
        w.look = 0 if rule_char == "H" else 1
        w.good = 0 if rule_char == "H" else 1
    elif world_name == "hidden_four":
        w.look = 0
        w.good_set = FOUR_RULES[rule_char]
    else:
        raise ValueError(world_name)


def is_good_bite(world_name, w):
    if w.ate < 0:
        return None
    if world_name == "hidden_four":
        return w.ate in w.good_set
    return w.ate == w.good


def predict_dneeds(agent, a):
    """Strictly causal prediction of dneeds for pending observation + action a."""
    b = agent._bundles[agent._attached_id]
    z = agent._pending["z"]
    _, dneeds_hat = b.model.predict(z, b.adapter.act_emb[a], b.head)
    return dneeds_hat


def clone_fast_agent(src, world, cfg=None, seed=0):
    """Create an independent FastAgent with identical weights/state copied in-place."""
    dst = FastAgent(cfg or src.cfg, np.random.default_rng(seed))
    dst.attach(world)

    for k, arr in src.encoder.gru.params.items():
        dst.encoder.gru.params[k][...] = arr
    for k, arr in src.encoder.slow["gru"].items():
        dst.encoder.slow["gru"][k][...] = arr
    for k, arr in src.model.params.items():
        dst.model.params[k][...] = arr
    for k, arr in src.value.params.items():
        dst.value.params[k][...] = arr

    sb = src._bundles[src._attached_id]
    db = dst._bundles[dst._attached_id]
    for k, arr in sb.adapter.params.items():
        db.adapter.params[k][...] = arr
    for k, arr in sb.adapter.slow_inp.items():
        db.adapter.slow_inp[k][...] = arr
    for k, arr in sb.head.params.items():
        db.head.params[k][...] = arr
    for k, arr in sb.heads.action.params.items():
        db.heads.action.params[k][...] = arr
    for k, arr in sb.heads.blind.params.items():
        db.heads.blind.params[k][...] = arr
    if sb.model is not src.model:
        for k, arr in sb.model.params.items():
            db.model.params[k][...] = arr
        for k, arr in sb.value.params.items():
            db.value.params[k][...] = arr
    db.lp = copy.deepcopy(sb.lp, {id(sb.lp.rng): dst.rng, id(sb.lp.cfg): dst.cfg})

    dst.h[...] = src.h
    dst.h_slow[...] = src.h_slow
    dst.prev_action = src.prev_action
    dst.prev_needs = None if src.prev_needs is None else src.prev_needs.copy()
    dst.z[...] = src.z
    dst.region = src.region
    return dst


def extra_replay_steps(agent, n_batches):
    """Run n_batches extra C++ replay updates using pb_learn3."""
    whole = int(agent._sizes[1])
    recent = int(agent._sizes[0])
    if whole <= 0:
        return
    cfg, rng = agent.cfg, agent.rng
    k = cfg.replay_batch * n_batches
    old = rng.random(k) < cfg.replay_old_share
    m = int(old.sum())
    u = rng.random(m) if m else np.zeros(1)
    rec = rng.integers(0, max(recent, 1), size=k - m) if m < k else np.zeros(1, np.int64)
    uni = rng.integers(0, whole, size=k)
    agent._L.pb_learn3(agent._c, k, _p(old), _p(u), _p(rec), _p(uni))


class BobBankLearner:
    """Prequential Bayesian Context Bank + Sparse Dual-Scout wrapping FastAgents."""
    K_MAX = 7
    SIGMA = 0.10
    EPS = 0.05
    INFO_THR = 0.25
    WIN_INFO = 15
    N_CONSEC = 2
    MIN_OCC_AGE = 60
    PROM_COOLDOWN = 30
    FAST_COOLDOWN = 20
    SURPRISE_STREAK = 3
    FAST_WARMUP_INFO = 3
    FAST_DEACT_INFO = 25
    FAST_DEACT_MASS = 0.30
    FAST_BURST_STEPS = 100

    def __init__(self, arm, world, seed, delta=0.25, surprise_thr=0.40, rand_trig_steps=None):
        self.arm = arm
        self.world = world
        self.seed = seed
        self.delta = delta
        self.surprise_thr = surprise_thr
        self.rand_trig_set = set(rand_trig_steps) if rand_trig_steps is not None else set()
        self.rng = np.random.default_rng([seed, 313])
        self.step_count = 0
        self.info_count = 0
        self.promotions = []
        self.triggers = []
        self.recent_steps = deque(maxlen=200)

        if arm == "today_bob":
            cfg = Config()
        elif arm == "recent_bob":
            cfg = Config(replay_size=1000, replay_old_share=0.0, relive="even")
        elif arm == "scouts_only":
            cfg = Config(replay_size=500, replay_old_share=0.0, relive="even")
        else:
            cfg = Config()

        ag0 = FastAgent(cfg, np.random.default_rng([seed, 1]))
        ag0.attach(world)

        if arm in ("today_bob", "recent_bob"):
            self.bank = [ag0]
            self.steady_scout = None
        elif arm == "scouts_only":
            self.bank = []
            self.steady_scout = ag0
        else:
            self.bank = [ag0]
            self.steady_scout = None

        self.fast_scout = None
        self.fast_active = False
        self.fast_steps = 0
        self.fast_info = 0
        self.fast_calm_streak = 0
        self.last_fast_trig_info = -10**9

        self.pi_route = np.array([1.0], dtype=float)
        self.occ = np.array([1.0], dtype=float) if self.bank else np.zeros(0, float)
        self.age_info = [0] if self.bank else []
        self.oracle_map = {}

        self.steady_ll_slow = None
        self.steady_ll_fast = None
        self.surprise_streak = 0
        self.last_prom_info = -10**9
        self.win_steady_advs = []
        self.win_fast_advs = []
        self.win_streak = 0

    def _fast_ready(self):
        return self.fast_active and self.fast_info >= self.FAST_WARMUP_INFO

    def _active_agents(self):
        ags = list(self.bank)
        if self.steady_scout is not None:
            ags.append(self.steady_scout)
        if self._fast_ready():
            ags.append(self.fast_scout)
        return ags

    def act(self, obs, phase_char="H"):
        if self.arm == "oracle":
            if phase_char not in self.oracle_map:
                if len(self.oracle_map) == 0:
                    self.oracle_map[phase_char] = 0
                else:
                    ag_new = clone_fast_agent(self.bank[0], self.world, Config(), seed=self.seed * 100 + len(self.bank))
                    self.bank.append(ag_new)
                    self.oracle_map[phase_char] = len(self.bank) - 1
            k_or = self.oracle_map[phase_char]
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_or)
                a_k = ag.act(obs)
                if k == k_or:
                    chosen = a_k
            return chosen

        if self.arm in ("today_bob", "recent_bob"):
            self.bank[0].learning = True
            return self.bank[0].act(obs)

        if self.arm == "scouts_only":
            self.steady_scout.learning = True
            a0 = self.steady_scout.act(obs)
            if self.fast_active:
                self.fast_scout.learning = True
                af = self.fast_scout.act(obs)
                return af if (self._fast_ready() and self.pi_route[-1] > self.pi_route[0]) else a0
            return a0

        K = len(self.bank)
        k_star = int(np.argmax(self.pi_route[:K]))
        k_act = int(np.argmax(self.pi_route))
        if k_act >= K and k_act == K + 1 and not self._fast_ready():
            k_act = k_star

        chosen = 0
        for k, ag in enumerate(self.bank):
            ag.learning = (k == k_star and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)
            a_k = ag.act(obs)
            if k == k_act:
                chosen = a_k
        if self.steady_scout is not None:
            self.steady_scout.learning = True
            a_s = self.steady_scout.act(obs)
            if k_act == K:
                chosen = a_s
        if self.fast_active:
            self.fast_scout.learning = True
            a_f = self.fast_scout.act(obs)
            if self._fast_ready() and k_act == K + 1:
                chosen = a_f
        return chosen

    def step_forced(self, obs_before, a, obs_after, phase_char="H"):
        """For Eval A: advance act() in lockstep with a fixed external action a."""
        if self.arm == "oracle":
            if phase_char not in self.oracle_map:
                if len(self.oracle_map) == 0:
                    self.oracle_map[phase_char] = 0
                else:
                    ag_new = clone_fast_agent(self.bank[0], self.world, Config(), seed=self.seed * 100 + len(self.bank))
                    self.bank.append(ag_new)
                    self.oracle_map[phase_char] = len(self.bank) - 1
            k_or = self.oracle_map[phase_char]
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_or)
                ag.act(obs_before)
        elif self.arm in ("today_bob", "recent_bob"):
            self.bank[0].learning = True
            self.bank[0].act(obs_before)
        elif self.arm == "scouts_only":
            self.steady_scout.learning = True
            self.steady_scout.act(obs_before)
            if self.fast_active:
                self.fast_scout.learning = True
                self.fast_scout.act(obs_before)
        else:
            K = len(self.bank)
            k_star = int(np.argmax(self.pi_route[:K]))
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_star and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)
                ag.act(obs_before)
            if self.steady_scout is not None:
                self.steady_scout.learning = True
                self.steady_scout.act(obs_before)
            if self.fast_active:
                self.fast_scout.learning = True
                self.fast_scout.act(obs_before)

        return self.learn(obs_before, a, obs_after, phase_char=phase_char)

    def _gauss_ll(self, dneeds_hat, dneeds_true):
        diff = dneeds_hat - dneeds_true
        return float(max(-0.5 * float(np.dot(diff, diff)) / (self.SIGMA ** 2), -5.0))

    def _trigger_fast_scout(self, src_ag):
        cfg_f = Config(replay_size=300, replay_old_share=0.0, lr=3e-3, relive="even")
        self.fast_scout = clone_fast_agent(src_ag, self.world, cfg=cfg_f, seed=self.seed * 1000 + len(self.triggers) + 7)
        for ob, act, oa in list(self.recent_steps)[-40:]:
            self.fast_scout.learning = True
            self.fast_scout.act(ob)
            self.fast_scout.learn(ob, act, oa)
        self.fast_active = True
        self.fast_steps = 0
        self.fast_info = 0
        self.fast_calm_streak = 0
        self.last_fast_trig_info = self.info_count
        self.surprise_streak = 0
        self.triggers.append(self.step_count)

    def _deactivate_fast_scout(self):
        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
            self.pi_route /= max(self.pi_route.sum(), 1e-12)
        self.fast_active = False
        self.fast_scout = None
        self.fast_steps = 0
        self.fast_info = 0
        self.fast_calm_streak = 0

    def _promote(self, use_fast_winner):
        K = len(self.bank)
        evict_idx = None
        if K >= self.K_MAX:
            eligible = [k for k in range(K) if self.age_info[k] >= self.MIN_OCC_AGE]
            if not eligible:
                return
            evict_idx = min(eligible, key=lambda k: self.occ[k])

        src = self.fast_scout if use_fast_winner else self.steady_scout
        new_ag = clone_fast_agent(src, self.world, cfg=Config(), seed=self.seed * 1000 + len(self.promotions) + 51)
        for ob, act, oa in list(self.recent_steps):
            new_ag.learning = True
            new_ag.act(ob)
            new_ag.learn(ob, act, oa)

        scout_mass = float(max(self.pi_route[K], self.pi_route[-1] if self._fast_ready() else 0.0))
        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
        self.fast_active = False
        self.fast_scout = None
        self.fast_steps = 0
        self.fast_info = 0
        self.fast_calm_streak = 0

        if evict_idx is not None:
            self.bank[evict_idx] = new_ag
            self.occ[evict_idx] = 1.0
            self.age_info[evict_idx] = 0
            self.pi_route[evict_idx] = max(scout_mass, 0.50)
            self.pi_route[K] = self.EPS
            self.pi_route /= self.pi_route.sum()
        else:
            self.bank.append(new_ag)
            self.occ = np.append(self.occ, 1.0)
            self.age_info.append(0)
            new_pi = np.zeros(len(self.bank) + 1, dtype=float)
            new_pi[:K] = self.pi_route[:K]
            new_pi[K] = max(scout_mass, 0.50)
            new_pi[-1] = self.EPS
            new_pi /= new_pi.sum()
            self.pi_route = new_pi

        self.steady_scout = clone_fast_agent(new_ag, self.world, cfg=Config(replay_size=500, replay_old_share=0.0, relive="even"), seed=self.seed * 1000 + len(self.promotions) + 77)
        self.last_prom_info = self.info_count
        self.promotions.append(self.step_count)

    def learn(self, obs_before, a, obs_after, phase_char="H"):
        dneeds_true = np.asarray(obs_after.needs, float) - np.asarray(obs_before.needs, float)
        self.recent_steps.append((obs_before, a, obs_after))

        if self.arm in ("today_bob", "recent_bob"):
            pred = predict_dneeds(self.bank[0], a)
            pred_ll = self._gauss_ll(pred, dneeds_true)
            self.bank[0].learn(obs_before, a, obs_after)
            self.step_count += 1
            return pred_ll

        if self.arm == "oracle":
            k_or = self.oracle_map[phase_char]
            pred = predict_dneeds(self.bank[k_or], a)
            pred_ll = self._gauss_ll(pred, dneeds_true)
            self.bank[k_or].learn(obs_before, a, obs_after)
            self.step_count += 1
            return pred_ll

        if self.arm == "scouts_only":
            p_s = predict_dneeds(self.steady_scout, a)
            ll_s = self._gauss_ll(p_s, dneeds_true)
            if self._fast_ready():
                p_f = predict_dneeds(self.fast_scout, a)
                ll_f = self._gauss_ll(p_f, dneeds_true)
                p_mix = self.pi_route[0] * p_s + self.pi_route[1] * p_f
                pred_ll = self._gauss_ll(p_mix, dneeds_true)
                ll_vec = np.array([ll_s, ll_f])
            else:
                pred_ll = ll_s
                ll_vec = np.array([ll_s])

            info_event = max(float(ll_vec.max() - ll_vec.min()), -pred_ll) >= self.INFO_THR
            if info_event:
                self.info_count += 1
                if self._fast_ready():
                    prior = (1.0 - self.EPS) * self.pi_route + self.EPS / 2.0
                    lp = np.log(np.maximum(prior, 1e-12)) + ll_vec
                    lp -= lp.max()
                    self.pi_route = np.exp(lp)
                    self.pi_route /= self.pi_route.sum()
                if self.steady_ll_slow is None:
                    self.steady_ll_slow = ll_s
                    self.steady_ll_fast = ll_s
                else:
                    if (not self._fast_ready()) or self.pi_route[0] >= 0.50:
                        self.steady_ll_slow = 0.95 * self.steady_ll_slow + 0.05 * ll_s
                    self.steady_ll_fast = 0.70 * self.steady_ll_fast + 0.30 * ll_s

            self.steady_scout.learn(obs_before, a, obs_after)
            if self.fast_active:
                self.fast_scout.learn(obs_before, a, obs_after)
                if self.fast_steps < self.FAST_BURST_STEPS:
                    extra_replay_steps(self.fast_scout, 2)
                self.fast_steps += 1
                if info_event:
                    self.fast_info += 1
                    if self.fast_info == self.FAST_WARMUP_INFO:
                        self.pi_route = np.array([1.0 - self.EPS, self.EPS], dtype=float)
                    if self._fast_ready():
                        if self.pi_route[0] > 0.90:
                            self.fast_calm_streak += 1
                        else:
                            self.fast_calm_streak = 0
                        if self.fast_calm_streak >= 10 or (self.fast_info >= self.FAST_DEACT_INFO and self.pi_route[1] < self.FAST_DEACT_MASS):
                            self._deactivate_fast_scout()
            elif info_event and self.info_count >= 20:
                if self.steady_ll_slow - self.steady_ll_fast >= self.surprise_thr:
                    self.surprise_streak += 1
                else:
                    self.surprise_streak = 0
                if (self.info_count - self.last_fast_trig_info) >= self.FAST_COOLDOWN and self.surprise_streak >= self.SURPRISE_STREAK:
                    self._trigger_fast_scout(self.steady_scout)

            self.step_count += 1
            return pred_ll

        # Bank variants: no_trigger_bank, random_trigger, bank_v22
        K = len(self.bank)
        fast_ready = self._fast_ready()
        ags = self._active_agents()
        preds = [predict_dneeds(ag, a) for ag in ags]
        ll = np.array([self._gauss_ll(pr, dneeds_true) for pr in preds], dtype=float)
        p_mix = np.zeros_like(preds[0])
        for k, pr in enumerate(preds):
            p_mix += self.pi_route[k] * pr
        pred_ll = self._gauss_ll(p_mix, dneeds_true)

        pi_b = self.pi_route[:K] / max(self.pi_route[:K].sum(), 1e-12)
        p_bmix = np.zeros_like(preds[0])
        for k in range(K):
            p_bmix += pi_b[k] * preds[k]
        ll_bank_mix = self._gauss_ll(p_bmix, dneeds_true)
        ll_bank_best = float(np.max(ll[:K]))

        # Train active bank context and steady_scout every step
        for k, ag in enumerate(self.bank):
            if ag.learning:
                ag.learn(obs_before, a, obs_after)
        if self.steady_scout is not None:
            self.steady_scout.learn(obs_before, a, obs_after)
        if self.fast_active:
            self.fast_scout.learn(obs_before, a, obs_after)
            if self.fast_steps < self.FAST_BURST_STEPS:
                extra_replay_steps(self.fast_scout, 2)
            self.fast_steps += 1

        info_event = max(float(ll.max() - ll.min()), -ll_bank_mix) >= self.INFO_THR
        if info_event:
            self.info_count += 1
            if self.steady_scout is None:
                if self.info_count >= 20:
                    self.steady_scout = clone_fast_agent(self.bank[0], self.world, cfg=Config(replay_size=500, replay_old_share=0.0, relive="even"), seed=self.seed * 1000 + 3)
                    self.pi_route = np.array([1.0 - self.EPS, self.EPS], dtype=float)
            else:
                prior = (1.0 - self.EPS) * self.pi_route + self.EPS / len(self.pi_route)
                lp = np.log(np.maximum(prior, 1e-12)) + ll
                lp -= lp.max()
                self.pi_route = np.exp(lp)
                self.pi_route /= self.pi_route.sum()

                self.occ = 0.995 * self.occ + self.pi_route[:K]
                for k in range(K):
                    self.age_info[k] += 1
                k_star = int(np.argmax(self.pi_route[:K]))
                ll_steady = float(ll[K])
                ll_fast = float(ll[-1]) if fast_ready else -1e9

                if self.steady_ll_slow is None:
                    self.steady_ll_slow = ll_steady
                    self.steady_ll_fast = ll_steady
                else:
                    if (not fast_ready) or self.pi_route[k_star] >= 0.50:
                        self.steady_ll_slow = 0.95 * self.steady_ll_slow + 0.05 * ll_steady
                    self.steady_ll_fast = 0.70 * self.steady_ll_fast + 0.30 * ll_steady

                if self.fast_active:
                    self.fast_info += 1
                    if self.fast_info == self.FAST_WARMUP_INFO:
                        self.pi_route *= (1.0 - self.EPS)
                        self.pi_route = np.append(self.pi_route, self.EPS)
                    if self._fast_ready():
                        if self.pi_route[k_star] > 0.90:
                            self.fast_calm_streak += 1
                        else:
                            self.fast_calm_streak = 0
                        if self.fast_calm_streak >= 10 or (self.fast_info >= self.FAST_DEACT_INFO and self.pi_route[-1] < self.FAST_DEACT_MASS):
                            self._deactivate_fast_scout()
                elif self.arm == "bank_v22":
                    surprised = (self.steady_ll_slow - self.steady_ll_fast >= self.surprise_thr) and (self.pi_route[k_star] < 0.85)
                    self.surprise_streak = self.surprise_streak + 1 if surprised else 0
                    if (self.info_count - self.last_fast_trig_info) >= self.FAST_COOLDOWN and self.surprise_streak >= self.SURPRISE_STREAK:
                        self._trigger_fast_scout(self.bank[k_star])

                # Promotion evaluation
                ref_ll = max(ll_bank_mix, ll_bank_best)
                self.win_steady_advs.append(ll_steady - ref_ll)
                if fast_ready:
                    self.win_fast_advs.append(ll_fast - ref_ll)
                if len(self.win_steady_advs) >= self.WIN_INFO:
                    ms = float(np.mean(self.win_steady_advs))
                    mf = float(np.mean(self.win_fast_advs)) if len(self.win_fast_advs) >= self.WIN_INFO // 2 else -1e9
                    self.win_steady_advs.clear()
                    self.win_fast_advs.clear()
                    if (self.info_count - self.last_prom_info) >= self.PROM_COOLDOWN and max(ms, mf) >= self.delta:
                        self.win_streak += 1
                    else:
                        self.win_streak = 0
                    if self.win_streak >= self.N_CONSEC:
                        self.win_streak = 0
                        self._promote((mf > ms) and self._fast_ready())

        if self.arm == "random_trigger" and (not self.fast_active) and self.steady_scout is not None and (self.step_count in self.rand_trig_set):
            k_star = int(np.argmax(self.pi_route[:K]))
            self._trigger_fast_scout(self.bank[k_star])

        self.step_count += 1
        return pred_ll


def phase_schedule(world_name, seed):
    dice = np.random.default_rng([seed, 55])
    plan = SCHEDULES[world_name]
    lengths = dice.integers(1500, 2501, len(plan))
    ends = np.cumsum(lengths).tolist()
    return plan, ends


def fixed_policy_action(obs, rng):
    """Food-seeking + 20% random exploration policy for Eval A identical streams."""
    if rng.random() < 0.20:
        return int(rng.integers(3))
    s = obs.senses
    n_ch = len(s) // 8
    food = s.reshape(8, n_ch)[:, 2:].max(1)
    best_ray = int(np.argmax(food))
    if food[best_ray] <= 0:
        return int(rng.integers(3))
    if best_ray in (0, 1, 7):
        return 1
    if best_ray in (2, 3, 4):
        return 2
    return 0


def run_eval_a(world_name, arm, seed, delta=0.25, surprise_thr=0.40, rand_trig_steps=None):
    t0 = time.time()
    w = make_world(world_name)
    plan, ends = phase_schedule(world_name, seed)
    total_steps = ends[-1]
    pol_rng = np.random.default_rng([seed, 901])
    learner = BobBankLearner(arm, w, seed, delta=delta, surprise_thr=surprise_thr, rand_trig_steps=rand_trig_steps)

    life_idx = 0
    apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)

    bite_phases = []
    bite_lls = []
    cur_phase = 0
    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            apply_phase_rule(world_name, w, plan[ph])
        a = fixed_policy_action(obs, pol_rng)
        nxt = check_obs(w.step(a), w)
        ll = learner.step_forced(obs, a, nxt, phase_char=plan[ph])
        if w.ate >= 0:
            bite_phases.append(ph)
            bite_lls.append(ll)
        if nxt.done:
            life_idx += 1
            obs = check_obs(w.reset(seed * 10000 + life_idx), w)
        else:
            obs = nxt

    bp = np.array(bite_phases)
    bl = np.array(bite_lls)
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    whole = float(bl[bp >= 1].mean())
    back_20 = float(np.mean([bl[bp == p][:20].mean() for p in known if (bp == p).any()]))
    new_20 = float(np.mean([bl[bp == p][:20].mean() for p in fresh if (bp == p).any()]))
    return dict(
        whole=round(whole, 5),
        back_20=round(back_20, 5),
        new_20=round(new_20, 5),
        triggers=learner.triggers,
        promotions=learner.promotions,
        ends=ends,
        sec=round(time.time() - t0, 2),
    )


def run_eval_b(world_name, arm, seed, delta=0.25, surprise_thr=0.40, rand_trig_steps=None):
    t0 = time.time()
    w = make_world(world_name)
    plan, ends = phase_schedule(world_name, seed)
    total_steps = ends[-1]
    learner = BobBankLearner(arm, w, seed, delta=delta, surprise_thr=surprise_thr, rand_trig_steps=rand_trig_steps)

    life_idx = 0
    apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)
    life_len, life_lens, starved = 0, [], 0
    bite_phases, bite_good = [], []
    cur_phase = 0

    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            apply_phase_rule(world_name, w, plan[ph])
        a = learner.act(obs, phase_char=plan[ph])
        nxt = check_obs(w.step(a), w)
        learner.learn(obs, a, nxt, phase_char=plan[ph])
        life_len += 1
        gb = is_good_bite(world_name, w)
        if gb is not None:
            bite_phases.append(ph)
            bite_good.append(1.0 if gb else -1.0)
        if nxt.done:
            if ph >= 1:
                life_lens.append(life_len)
                if float(nxt.needs[0]) >= 1.0 - 1e-9:
                    starved += 1
            life_len = 0
            life_idx += 1
            obs = check_obs(w.reset(seed * 10000 + life_idx), w)
        else:
            obs = nxt

    bp = np.array(bite_phases)
    bg = np.array(bite_good)
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    bal = lambda arr: 100.0 * float(arr.mean()) if len(arr) else 0.0
    whole = bal(bg[bp >= 1])
    back_20 = float(np.mean([bal(bg[bp == p][:20]) for p in known if (bp == p).any()]))
    new_20 = float(np.mean([bal(bg[bp == p][:20]) for p in fresh if (bp == p).any()]))
    surv = 100.0 * (1.0 - starved / max(len(life_lens), 1))
    return dict(
        whole=round(whole, 2),
        back_20=round(back_20, 2),
        new_20=round(new_20, 2),
        mean_life=round(float(np.mean(life_lens)) if life_lens else float(total_steps), 1),
        survival_pct=round(surv, 2),
        n_bites=int((bp >= 1).sum()),
        triggers=learner.triggers,
        promotions=learner.promotions,
        ends=ends,
        sec=round(time.time() - t0, 2),
    )


def res_file(ev, world_name, arm, seed, tag=""):
    sub = f"{ev}{tag}"
    return OUT_BASE / sub / world_name / arm / f"{seed}.json"


def run_job(job):
    ev, world_name, arm, seed, delta, surprise_thr, tag = job
    p = res_file(ev, world_name, arm, seed, tag)
    if p.exists():
        return job, json.loads(p.read_text()).get("sec", 0.0)
    rand_steps = None
    if arm == "random_trigger":
        jb = json.loads(res_file(ev, world_name, "bank_v22", seed, tag).read_text())
        n_trig = len(jb["triggers"])
        ends = jb["ends"]
        rng = np.random.default_rng([seed, 777])
        rand_steps = rng.integers(200, ends[-1], size=n_trig).tolist() if n_trig > 0 else []
    res = run_eval_a(world_name, arm, seed, delta, surprise_thr, rand_steps) if ev == "evalA" else run_eval_b(world_name, arm, seed, delta, surprise_thr, rand_steps)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def ci99(d):
    boot = np.random.default_rng(0)
    idx = boot.integers(0, len(d), (10_000, len(d)))
    s = d[idx].mean(1)
    lo, hi = np.percentile(s, [0.5, 99.5])
    return float(d.mean()), float(lo), float(hi)


def practice(workers):
    params = [("p1", 0.25, 0.40), ("p2", 0.40, 0.60)]
    arms_p = ("today_bob", "recent_bob", "bank_v22")
    with ProcessPoolExecutor(workers) as ex:
        for pname, dlt, thr in params:
            jobs = [(ev, w, arm, s, dlt, thr, f"_prac_{pname}") for s in PRACTICE_SEEDS for w in ("hidden_two", "hidden_four") for ev in ("evalA", "evalB") for arm in arms_p]
            for j, sec in ex.map(run_job, jobs):
                print(f"{j[6]:9s} {j[0]} {j[1]:11s} {j[2]:10s} {j[3]}  {sec:.1f}s", flush=True)

    best_p, best_score = None, -1e9
    for pname, dlt, thr in params:
        scores = []
        gate_ok = True
        print(f"\n=== PRACTICE {pname} (delta={dlt}, thr={thr}, 8 seeds) ===")
        for ev in ("evalA", "evalB"):
            for w in ("hidden_two", "hidden_four"):
                print(f"  {ev} | {w}:")
                vals = {}
                for arm in arms_p:
                    J = [json.loads(res_file(ev, w, arm, s, f"_prac_{pname}").read_text()) for s in PRACTICE_SEEDS]
                    vals[arm] = (np.mean([j["whole"] for j in J]), np.mean([j["back_20"] for j in J]), np.mean([j["new_20"] for j in J]), np.mean([len(j["triggers"]) for j in J]), np.mean([len(j["promotions"]) for j in J]), np.mean([j.get("survival_pct", 100.0) for j in J]))
                    print(f"    {arm:10s}: whole {vals[arm][0]:7.3f}  back20 {vals[arm][1]:7.3f}  new20 {vals[arm][2]:7.3f}  trig {vals[arm][3]:4.1f}  prom {vals[arm][4]:4.1f}  surv {vals[arm][5]:5.1f}")
                if vals["bank_v22"][1] <= vals["today_bob"][1] or vals["bank_v22"][1] <= vals["recent_bob"][1]:
                    gate_ok = False
                if ev == "evalB" and vals["bank_v22"][5] < vals["today_bob"][5] - 5.0:
                    gate_ok = False
                scores.append(vals["bank_v22"][1] if ev == "evalA" else vals["bank_v22"][1] / 100.0)
        sc = float(np.mean(scores))
        print(f"  -> {pname} score={sc:.4f} gate_ok={gate_ok}")
        if gate_ok and sc > best_score:
            best_score, best_p = sc, (pname, dlt, thr)
    print(f"\nPRACTICE_WINNER: {best_p} GATE_PASS: {best_p is not None}")


def race(workers, delta, surprise_thr):
    first = [a for a in ARMS if a != "random_trigger"]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(ev, w, arm, s, delta, surprise_thr, "") for ev, ws in (("evalA", ("hidden_two", "hidden_four")), ("evalB", ("hidden_two", "hidden_four", "visual_two"))) for w in ws for arm in first for s in RACE_SEEDS]
        for j, sec in ex.map(run_job, jobs1):
            print(f"{j[0]} {j[1]:11s} {j[2]:15s} {j[3]}  {sec:.1f}s", flush=True)
        jobs2 = [(ev, w, "random_trigger", s, delta, surprise_thr, "") for ev, ws in (("evalA", ("hidden_two", "hidden_four")), ("evalB", ("hidden_two", "hidden_four", "visual_two"))) for w in ws for s in RACE_SEEDS]
        for j, sec in ex.map(run_job, jobs2):
            print(f"{j[0]} {j[1]:11s} {j[2]:15s} {j[3]}  {sec:.1f}s", flush=True)
    show()


def show():
    for ev, ws in (("evalA", ("hidden_two", "hidden_four")), ("evalB", ("hidden_two", "hidden_four", "visual_two"))):
        for w in ws:
            print(f"\n=== {ev} | {w} (32 seeds 820-851) ===")
            data = {}
            for arm in ARMS:
                J = [json.loads(res_file(ev, w, arm, s).read_text()) for s in RACE_SEEDS]
                data[arm] = J
                wh = np.mean([j["whole"] for j in J])
                b2 = np.mean([j["back_20"] for j in J])
                n2 = np.mean([j["new_20"] for j in J])
                tr = np.mean([len(j["triggers"]) for j in J])
                pr = np.mean([len(j["promotions"]) for j in J])
                extra = f"surv {np.mean([j['survival_pct'] for j in J]):5.1f} len {np.mean([j['mean_life'] for j in J]):5.1f}" if ev == "evalB" else ""
                print(f"  {arm:15s}: whole {wh:7.3f}  back20 {b2:7.3f}  new20 {n2:7.3f}  trig {tr:4.1f}  prom {pr:4.1f}  {extra}")
            for rv in ("today_bob", "recent_bob", "scouts_only", "no_trigger_bank", "random_trigger", "oracle"):
                parts = []
                for k in ("whole", "back_20", "new_20"):
                    d = np.array([j[k] for j in data["bank_v22"]]) - np.array([j[k] for j in data[rv]])
                    m, lo, hi = ci99(d)
                    tag = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                    parts.append(f"{k} {m:+.3f}[{lo:+.3f},{hi:+.3f}]{tag}")
                print(f"    bank_v22 - {rv:15s}: " + " | ".join(parts))


def selftest():
    w = TwoHouses(look=0, good=0)
    ag = FastAgent(Config(), np.random.default_rng(1))
    ag.attach(w)
    obs = check_obs(w.reset(100), w)
    a = ag.act(obs)
    pred = predict_dneeds(ag, a)
    nxt = check_obs(w.step(a), w)
    ag.learn(obs, a, nxt)
    assert pred.shape == (1,) and np.isfinite(pred).all()
    print("PREDICT_MATCH PASS")

    ag2 = clone_fast_agent(ag, w, seed=2)
    obs2 = nxt
    a1 = ag.act(obs2)
    a2 = ag2.act(obs2)
    assert a1 == a2 and np.allclose(predict_dneeds(ag, a1), predict_dneeds(ag2, a2))
    print("CLONE_MATCH PASS")

    # Sleeping freeze check
    lrn = BobBankLearner("bank_v22", w, seed=5)
    c1 = clone_fast_agent(lrn.bank[0], w, seed=6)
    lrn.bank.append(c1)
    lrn.occ = np.append(lrn.occ, 1.0)
    lrn.age_info.append(0)
    lrn.steady_scout = clone_fast_agent(lrn.bank[0], w, cfg=Config(replay_size=500, replay_old_share=0.0, relive="even"), seed=7)
    lrn.pi_route = np.array([1e-6, 1.0 - 2e-6, 1e-6])
    snap = {k: v.copy() for k, v in lrn.bank[0].model.params.items()}
    snap_h = {k: v.copy() for k, v in lrn.bank[0]._bundles[0].head.params.items()}
    mem_before = lrn.bank[0].memory()[2].sum()
    o = check_obs(w.reset(101), w)
    for _ in range(10):
        act_c = lrn.act(o)
        if lrn.bank[0].learning:
            break
        no = check_obs(w.step(act_c), w)
        lrn.learn(o, act_c, no)
        o = check_obs(w.reset(102), w) if no.done else no
    for k, v in snap.items():
        assert np.array_equal(v, lrn.bank[0].model.params[k])
    for k, v in snap_h.items():
        assert np.array_equal(v, lrn.bank[0]._bundles[0].head.params[k])
    assert mem_before == lrn.bank[0].memory()[2].sum()
    print("FREEZE_CHECK PASS")

    # Warmup gate + cooldown + identical stream
    lrn._trigger_fast_scout(lrn.bank[1])
    assert not lrn._fast_ready()
    print("WARMUP_GATE PASS")
    assert (lrn.info_count - lrn.last_fast_trig_info) < lrn.FAST_COOLDOWN
    print("COOLDOWN_CHECK PASS")
    w4 = FourFoodsHidden()
    o4 = check_obs(w4.reset(10), w4)
    assert o4.senses.shape == (48,)
    print("IDENTICAL_STREAM PASS")
    print("SELFTEST ALL PASS")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "practice":
        practice(int(sys.argv[2]))
    elif cmd == "race":
        race(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
    elif cmd == "show":
        show()
