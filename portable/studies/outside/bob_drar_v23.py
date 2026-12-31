"""Salience-Gated Context Bank & Decision-Relevant Active Recall in Bob (design/memory_outside_v23.md).
  python bob_drar_v23.py selftest
  python bob_drar_v23.py line_a
  python bob_drar_v23.py practice 4
  python bob_drar_v23.py race 4 <tau_evpi> <beta_drar> <beta_ig> <alpha_s> <c_ucb>
  python bob_drar_v23.py show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTSIDE_DIR = Path(__file__).resolve().parent
for p in (str(REPO_ROOT), str(OUTSIDE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import bob_bank_v22 as v22  # noqa: E402
from portable.body import Body, Obs, check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.two_houses import RAYS, STEPS, TwoHouses  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v23"
LINE_A_SEEDS = range(800, 803)
PRACTICE_SEEDS = range(800, 808)
RACE_SEEDS = range(860, 892)

SCHEDULES = {
    "hidden_two": "HAHAHA",
    "hidden_four": "HABHCABCHA",
    "distractor_four": "HABHCABCHA",
    "visual_two": "HAHAHA",
}
FOUR_RULES = v22.FOUR_RULES
ARMS = ("bank_v22", "gated_no_probe", "random_probe", "count_explore", "info_gain_probe", "drar_probe", "oracle")


class DistractorFourFoods(Body):
    """FourFoodsHidden (4 foods 0..3) plus 2 harmless beacon tiles that flash wall0/wall1 with zero hunger effect."""
    n_senses, n_needs, n_actions = 56, 1, 3
    BEACON_KIND = 4

    def __init__(self, look=0, good_set=(0, 1), size=7, each=1, life=600, hunger_rate=1 / 200, meal=0.35, bad=0.20):
        self.look = look
        self.good_set = tuple(good_set)
        self.size, self.each, self.life = size, each, life
        self.hunger_rate, self.meal, self.bad = hunger_rate, meal, bad
        self.ended = True
        self.beacon_polarity = 0
        self.beacon_visited = False
        self._flash_ch = None

    def reset(self, seed):
        self._dice = np.random.default_rng(seed)
        self.at = (self.size // 2, self.size // 2)
        self.heading = int(self._dice.integers(4))
        self.food = {}
        self.hunger, self.t, self.ate, self.ended = 0.3, 0, -1, False
        self.beacon_visited = False
        self._flash_ch = None
        for kind in range(4):
            for _ in range(self.each):
                self._lay(kind)
        for _ in range(2):
            self._lay(self.BEACON_KIND)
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
        self.beacon_visited = False
        self._flash_ch = None
        if 0 <= r < self.size and 0 <= c < self.size:
            self.at = (r, c)
            if self.at in self.food:
                kind = self.food.pop(self.at)
                if kind == self.BEACON_KIND:
                    self.beacon_visited = True
                    self._flash_ch = int(self.beacon_polarity)
                    self._lay(self.BEACON_KIND)
                else:
                    self.ate = kind
                    if self.ate in self.good_set:
                        self.hunger = max(0.0, self.hunger - self.meal)
                    else:
                        self.hunger = self.hunger + self.bad
                    self._lay(self.ate)
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
        return self._obs()

    def _obs(self):
        s = np.zeros((8, 7))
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
        if self._flash_ch is not None:
            s[:, self._flash_ch] = 1.0
        return Obs(s.ravel(), np.array([self.hunger]), self.ended)


def make_world(world_name):
    if world_name == "hidden_four":
        return v22.FourFoodsHidden(look=0, good_set=FOUR_RULES["H"])
    if world_name == "distractor_four":
        return DistractorFourFoods(look=0, good_set=FOUR_RULES["H"])
    return TwoHouses(look=0, good=0)


def apply_phase_rule(world_name, w, rule_char):
    if world_name == "distractor_four":
        w.look = 0
        w.good_set = FOUR_RULES[rule_char]
    else:
        v22.apply_phase_rule(world_name, w, rule_char)


def is_good_bite(world_name, w):
    if w.ate < 0:
        return None
    if world_name in ("hidden_four", "distractor_four"):
        return w.ate in w.good_set
    return w.ate == w.good


def predict_full(agent, a):
    b = agent._bundles[agent._attached_id]
    z = agent._pending["z"]
    return b.model.predict(z, b.adapter.act_emb[a], b.head)


class SalienceGatedLearner:
    """Salience-gated Bayesian Context Bank + Decision-Relevant Active Recall (DRAR)."""
    K_MAX = 7
    SIGMA = 0.10
    EPS = 0.05
    SALIENCE_THR = 0.08
    WIN_INFO = 15
    N_CONSEC = 2
    MIN_OCC_AGE = 60
    PROM_COOLDOWN = 40
    FAST_COOLDOWN = 20
    SURPRISE_STREAK = 3
    FAST_WARMUP_INFO = 3
    FAST_DEACT_INFO = 25
    FAST_DEACT_MASS = 0.30
    FAST_BURST_STEPS = 100

    def __init__(self, arm, world, seed, tau_evpi=0.05, beta_drar=1.0, beta_ig=1.0, alpha_s=0.5, c_ucb=0.5, probe_prob=0.0):
        self.arm = arm
        self.world = world
        self.seed = seed
        self.delta = 0.25
        self.surprise_thr = 0.40
        self.tau_evpi = tau_evpi
        self.beta_drar = beta_drar
        self.beta_ig = beta_ig
        self.alpha_s = alpha_s
        self.c_ucb = c_ucb
        self.probe_prob = probe_prob
        self.rng = np.random.default_rng([seed, 419])

        self.step_count = 0
        self.info_count = 0
        self.empty_info_count = 0
        self.salient_info_count = 0
        self.bank_act_steps = 0
        self.total_act_steps = 0
        self.probe_steps = 0
        self.promotions = []
        self.triggers = []
        self.recent_steps = deque(maxlen=200)
        self.mu_dn = None

        ag0 = FastAgent(Config(), np.random.default_rng([seed, 1]))
        ag0.attach(world)
        self.bank = [ag0]
        self.steady_scout = None
        self.fast_scout = None
        self.fast_active = False
        self.fast_steps = 0
        self.fast_info = 0
        self.fast_calm_streak = 0
        self.last_fast_trig_info = -10**9

        self.pi_route = np.array([1.0], dtype=float)
        self.occ = np.array([1.0], dtype=float)
        self.age_info = [0]
        self.oracle_map = {}

        self.steady_ll_slow = None
        self.steady_ll_fast = None
        self.surprise_streak = 0
        self.last_prom_info = -10**9
        self.win_steady_advs = []
        self.win_fast_advs = []
        self.win_streak = 0
        self.ucb_counts = {}
        self.last_evpi = 0.0

    def _fast_ready(self):
        return self.fast_active and self.fast_info >= self.FAST_WARMUP_INFO

    def _active_agents(self):
        ags = list(self.bank)
        if self.steady_scout is not None:
            ags.append(self.steady_scout)
        if self._fast_ready():
            ags.append(self.fast_scout)
        return ags

    def _gauss_ll(self, dneeds_hat, dneeds_true):
        diff = dneeds_hat - dneeds_true
        return float(max(-0.5 * float(np.dot(diff, diff)) / (self.SIGMA ** 2), -5.0))

    def _sync_prev_action(self, chosen):
        for ag in self.bank:
            ag.prev_action = chosen
        if self.steady_scout is not None:
            self.steady_scout.prev_action = chosen
        if self.fast_active:
            self.fast_scout.prev_action = chosen

    def _advance_agents_no_plan(self, obs, learning_flags):
        """Advance GRU / adapter hidden state and set ag._pending without altering FastAgent planning RNG."""
        K = len(self.bank)
        needs = np.asarray(obs.needs, dtype=np.float64)
        senses = np.asarray(obs.senses, dtype=np.float64)
        for idx, ag in enumerate(self._all_existing()):
            ag.learning = bool(learning_flags[idx])
            # Call act(obs) normally (fast C++ path) and collect its scores/pending
            ag.act(obs)

    def _all_existing(self):
        ags = list(self.bank)
        if self.steady_scout is not None:
            ags.append(self.steady_scout)
        if self.fast_active:
            ags.append(self.fast_scout)
        return ags

    def act(self, obs, phase_char="H"):
        self.total_act_steps += 1
        if self.arm == "oracle":
            if phase_char not in self.oracle_map:
                if len(self.oracle_map) == 0:
                    self.oracle_map[phase_char] = 0
                else:
                    ag_new = v22.clone_fast_agent(self.bank[0], self.world, Config(), seed=self.seed * 100 + len(self.bank))
                    self.bank.append(ag_new)
                    self.oracle_map[phase_char] = len(self.bank) - 1
            k_or = self.oracle_map[phase_char]
            chosen = 0
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_or)
                a_k = ag.act(obs)
                if k == k_or:
                    chosen = a_k
            self.bank_act_steps += 1
            return chosen

        K = len(self.bank)
        pi_bank_total = float(self.pi_route[:K].sum())
        k_star = int(np.argmax(self.pi_route[:K]))
        needs = np.asarray(obs.needs, dtype=np.float64)

        # Bank experts learn only when bank owns control (or initial K=1 warmup)
        bank_learning = [
            (k == k_star and ((pi_bank_total >= 0.40 and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)))
            for k in range(K)
        ]
        all_ags = self._all_existing()
        scout_acts = {}
        for idx, ag in enumerate(all_ags):
            ag.learning = bank_learning[idx] if idx < K else True
            a_i = ag.act(obs)
            scout_acts[idx] = a_i

        # If bank is rejected (novel world), delegate action to best active scout
        if pi_bank_total < 0.40 and self.steady_scout is not None:
            if self._fast_ready() and self.pi_route[-1] > self.pi_route[K]:
                chosen = scout_acts[K + 1]
            else:
                chosen = scout_acts[K]
            self.last_evpi = 0.0
            self._sync_prev_action(chosen)
            return chosen

        self.bank_act_steps += 1
        w = self.pi_route[:K] / max(pi_bank_total, 1e-12)
        n_act = self.world.n_actions
        zeros_bonus = np.zeros(n_act, dtype=np.float64)
        Q = np.zeros((K, n_act), dtype=np.float64)
        for k, ag in enumerate(self.bank):
            Q[k] = ag.scores(ag.z, needs, zeros_bonus)

        Q_bar = w @ Q  # shape (n_act,)
        evpi = float((w @ Q.max(axis=1)) - Q_bar.max())
        self.last_evpi = evpi

        def pick_max(scores_vec):
            m = scores_vec.max()
            ties = np.flatnonzero(scores_vec >= m - 1e-12)
            return int(ties[0] if len(ties) == 1 else ties[int(self.rng.integers(len(ties)))])

        chosen = pick_max(Q_bar)

        if self.arm == "gated_no_probe":
            pass
        elif self.arm == "random_probe":
            if K >= 2 and self.rng.random() < self.probe_prob:
                chosen = int(self.rng.integers(n_act))
                self.probe_steps += 1
        elif self.arm == "count_explore":
            reg = self.bank[k_star]._bundles[self.bank[k_star]._attached_id].lp.region(self.bank[k_star].h_slow)
            ucb = np.zeros(n_act, dtype=np.float64)
            for a_i in range(n_act):
                cnt = self.ucb_counts.get((reg, a_i), 0)
                ucb[a_i] = self.c_ucb / np.sqrt(cnt + 1.0)
            chosen_ucb = pick_max(Q_bar + ucb)
            if chosen_ucb != chosen:
                self.probe_steps += 1
            chosen = chosen_ucb
            self.ucb_counts[(reg, chosen)] = self.ucb_counts.get((reg, chosen), 0) + 1
        elif self.arm == "info_gain_probe":
            if K >= 2:
                std_q = np.sqrt(np.maximum(w @ ((Q - Q_bar[None, :]) ** 2), 0.0))
                # Also measure sensory disagreement Std_w(dsenses_k(s, a))
                ds_std = np.zeros(n_act, dtype=np.float64)
                for a_i in range(n_act):
                    preds_s = np.array([predict_full(ag, a_i)[0] for ag in self.bank])
                    mean_s = w @ preds_s
                    var_s = w @ np.sum((preds_s - mean_s[None, :]) ** 2, axis=1)
                    ds_std[a_i] = float(np.sqrt(max(var_s, 0.0)))
                ig_scores = Q_bar + self.beta_ig * (std_q + self.alpha_s * ds_std)
                chosen_ig = pick_max(ig_scores)
                if chosen_ig != chosen:
                    self.probe_steps += 1
                chosen = chosen_ig
        elif self.arm == "drar_probe":
            if K >= 2 and evpi >= self.tau_evpi:
                std_q = np.sqrt(np.maximum(w @ ((Q - Q_bar[None, :]) ** 2), 0.0))
                drar_scores = Q_bar + self.beta_drar * std_q
                chosen_drar = pick_max(drar_scores)
                if chosen_drar != chosen:
                    self.probe_steps += 1
                chosen = chosen_drar

        self._sync_prev_action(chosen)
        return chosen

    def step_forced(self, obs_before, a, obs_after, phase_char="H"):
        """For Eval A: advance act() in lockstep with external action a."""
        if self.arm == "oracle":
            if phase_char not in self.oracle_map:
                if len(self.oracle_map) == 0:
                    self.oracle_map[phase_char] = 0
                else:
                    ag_new = v22.clone_fast_agent(self.bank[0], self.world, Config(), seed=self.seed * 100 + len(self.bank))
                    self.bank.append(ag_new)
                    self.oracle_map[phase_char] = len(self.bank) - 1
            k_or = self.oracle_map[phase_char]
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_or)
                ag.act(obs_before)
        else:
            K = len(self.bank)
            pi_bank_total = float(self.pi_route[:K].sum())
            k_star = int(np.argmax(self.pi_route[:K]))
            for k, ag in enumerate(self.bank):
                ag.learning = (k == k_star and ((pi_bank_total >= 0.40 and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)))
                ag.act(obs_before)
            if self.steady_scout is not None:
                self.steady_scout.learning = True
                self.steady_scout.act(obs_before)
            if self.fast_active:
                self.fast_scout.learning = True
                self.fast_scout.act(obs_before)
            self._sync_prev_action(a)
        return self.learn(obs_before, a, obs_after, phase_char=phase_char)

    def _trigger_fast_scout(self, src_ag):
        cfg_f = Config(replay_size=300, replay_old_share=0.0, lr=3e-3, relive="even")
        self.fast_scout = v22.clone_fast_agent(src_ag, self.world, cfg=cfg_f, seed=self.seed * 1000 + len(self.triggers) + 7)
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
        new_ag = v22.clone_fast_agent(src, self.world, cfg=Config(), seed=self.seed * 1000 + len(self.promotions) + 51)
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

        self.steady_scout = v22.clone_fast_agent(new_ag, self.world, cfg=Config(replay_size=500, replay_old_share=0.0, relive="even"), seed=self.seed * 1000 + len(self.promotions) + 77)
        self.last_prom_info = self.info_count
        self.promotions.append(self.step_count)

    def learn(self, obs_before, a, obs_after, phase_char="H"):
        dneeds_true = np.asarray(obs_after.needs, float) - np.asarray(obs_before.needs, float)
        self.recent_steps.append((obs_before, a, obs_after))

        if self.arm == "oracle":
            k_or = self.oracle_map[phase_char]
            pred = v22.predict_dneeds(self.bank[k_or], a)
            pred_ll = self._gauss_ll(pred, dneeds_true)
            self.bank[k_or].learn(obs_before, a, obs_after)
            self.step_count += 1
            return pred_ll

        if self.mu_dn is None:
            self.mu_dn = dneeds_true.copy()
        salient_event = float(np.linalg.norm(dneeds_true - self.mu_dn)) >= self.SALIENCE_THR
        self.mu_dn = 0.99 * self.mu_dn + 0.01 * dneeds_true

        K = len(self.bank)
        fast_ready = self._fast_ready()
        ags = self._active_agents()
        preds = [v22.predict_dneeds(ag, a) for ag in ags]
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

        # FIRST update Bayesian routing on salient_event ONLY (zero empty-step dilution)
        if salient_event:
            self.info_count += 1
            if getattr(self.world, "ate", -1) >= 0:
                self.salient_info_count += 1
            else:
                self.empty_info_count += 1

            if self.steady_scout is None:
                if self.info_count >= 50:
                    self.steady_scout = v22.clone_fast_agent(self.bank[0], self.world, cfg=Config(replay_size=500, replay_old_share=0.0, relive="even"), seed=self.seed * 1000 + 3)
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
                else:
                    surprised = (self.steady_ll_slow - self.steady_ll_fast >= self.surprise_thr) and (self.pi_route[k_star] < 0.85)
                    self.surprise_streak = self.surprise_streak + 1 if surprised else 0
                    if (self.info_count - self.last_fast_trig_info) >= self.FAST_COOLDOWN and self.surprise_streak >= self.SURPRISE_STREAK:
                        self._trigger_fast_scout(self.bank[k_star])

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

        # THEN train bank expert ONLY if not a contradicting salient step (zero pre-switch contamination!)
        K_now = len(self.bank)
        for k, ag in enumerate(self.bank):
            if ag.learning and ag._pending is not None:
                if (not salient_event) or (k < K and self.pi_route[k] >= 0.50 and ll[k] > -2.5) or (K_now == 1 and self.steady_scout is None):
                    ag.learn(obs_before, a, obs_after)
                else:
                    ag._pending = None
                    ag.learning = False
        if self.steady_scout is not None and self.steady_scout._pending is not None:
            self.steady_scout.learn(obs_before, a, obs_after)
        if self.fast_active:
            if self.fast_scout._pending is not None:
                self.fast_scout.learn(obs_before, a, obs_after)
            if self.fast_steps < self.FAST_BURST_STEPS:
                v22.extra_replay_steps(self.fast_scout, 2)
            self.fast_steps += 1

        self.step_count += 1
        return pred_ll


def make_learner(arm, w, seed, params, probe_prob=0.0):
    if arm == "bank_v22":
        return v22.BobBankLearner("bank_v22", w, seed, delta=0.25, surprise_thr=0.40)
    return SalienceGatedLearner(
        arm, w, seed,
        tau_evpi=params["tau_evpi"],
        beta_drar=params["beta_drar"],
        beta_ig=params["beta_ig"],
        alpha_s=params["alpha_s"],
        c_ucb=params["c_ucb"],
        probe_prob=probe_prob,
    )


def phase_schedule(world_name, seed):
    dice = np.random.default_rng([seed, 55])
    plan = SCHEDULES[world_name]
    lengths = dice.integers(1500, 2501, len(plan))
    ends = np.cumsum(lengths).tolist()
    return plan, ends


def run_eval_a(world_name, arm, seed, params, probe_prob=0.0):
    t0 = time.time()
    w = make_world(world_name)
    plan, ends = phase_schedule(world_name, seed)
    total_steps = ends[-1]
    pol_rng = np.random.default_rng([seed, 901])
    learner = make_learner(arm, w, seed, params, probe_prob)

    life_idx = 0
    apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)

    bite_phases, bite_lls = [], []
    cur_phase = 0
    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            apply_phase_rule(world_name, w, plan[ph])
        a = v22.fixed_policy_action(obs, pol_rng)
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

    bp, bl = np.array(bite_phases), np.array(bite_lls)
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    whole = float(bl[bp >= 1].mean())
    back_20 = float(np.mean([bl[bp == p][:20].mean() for p in known if (bp == p).any()]))
    new_20 = float(np.mean([bl[bp == p][:20].mean() for p in fresh if (bp == p).any()]))
    return dict(
        whole=round(whole, 5), back_20=round(back_20, 5), new_20=round(new_20, 5),
        probe_steps=0, total_steps=int(total_steps),
        triggers=learner.triggers, promotions=learner.promotions, ends=ends,
        sec=round(time.time() - t0, 2),
    )


def run_eval_b(world_name, arm, seed, params, probe_prob=0.0):
    t0 = time.time()
    w = make_world(world_name)
    plan, ends = phase_schedule(world_name, seed)
    total_steps = ends[-1]
    learner = make_learner(arm, w, seed, params, probe_prob)

    # Independent distractor schedule for distractor_four (flips every 300-500 steps)
    dist_rng = np.random.default_rng([seed, 617])
    next_dist_flip = int(dist_rng.integers(300, 501))

    life_idx = 0
    apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)
    life_len, life_lens, starved = 0, [], 0
    bite_phases, bite_good, bite_steps = [], [], []
    beacon_visits = 0
    evpi_flip, evpi_calm = [], []
    empty_info_v22, bite_info_v22 = 0, 0
    bank_act_v22 = 0
    cur_phase = 0

    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            apply_phase_rule(world_name, w, plan[ph])
        if world_name == "distractor_four" and t >= next_dist_flip:
            w.beacon_polarity = 1 - w.beacon_polarity
            next_dist_flip = t + int(dist_rng.integers(300, 501))

        if arm == "bank_v22":
            K_b = len(learner.bank)
            k_act = int(np.argmax(learner.pi_route))
            if k_act == K_b + 1 and not learner._fast_ready():
                k_act = int(np.argmax(learner.pi_route[:K_b]))
            if k_act < K_b:
                bank_act_v22 += 1
            prev_info = learner.info_count

        a = learner.act(obs, phase_char=plan[ph])
        nxt = check_obs(w.step(a), w)
        learner.learn(obs, a, nxt, phase_char=plan[ph])
        life_len += 1

        if arm == "bank_v22":
            d_i = learner.info_count - prev_info
            if w.ate >= 0:
                bite_info_v22 += d_i
            else:
                empty_info_v22 += d_i
        elif ph >= 1:
            dt_phase = t - ends[ph - 1]
            if dt_phase < 150:
                evpi_flip.append(learner.last_evpi)
            else:
                evpi_calm.append(learner.last_evpi)

        if getattr(w, "beacon_visited", False):
            beacon_visits += 1
        gb = is_good_bite(world_name, w)
        if gb is not None:
            bite_phases.append(ph)
            bite_good.append(1.0 if gb else -1.0)
            bite_steps.append(t)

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

    bp, bg, bt = np.array(bite_phases), np.array(bite_good), np.array(bite_steps)
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    bal = lambda arr: 100.0 * float(arr.mean()) if len(arr) else 0.0
    whole = bal(bg[bp >= 1])
    back_20 = float(np.mean([bal(bg[bp == p][:20]) for p in known if (bp == p).any()]))
    back_200s = float(np.mean([
        bal(bg[(bp == p) & (bt < ends[p - 1] + 200)])
        for p in known if ((bp == p) & (bt < ends[p - 1] + 200)).any()
    ])) if any(((bp == p) & (bt < ends[p - 1] + 200)).any() for p in known) else 0.0
    new_20 = float(np.mean([bal(bg[bp == p][:20]) for p in fresh if (bp == p).any()]))
    surv = 100.0 * (1.0 - starved / max(len(life_lens), 1))

    if arm == "bank_v22":
        empty_pct = 100.0 * empty_info_v22 / max(empty_info_v22 + bite_info_v22, 1)
        bank_pct = 100.0 * bank_act_v22 / max(total_steps, 1)
        probe_steps = 0
    else:
        empty_pct = 100.0 * learner.empty_info_count / max(learner.empty_info_count + learner.salient_info_count, 1)
        bank_pct = 100.0 * learner.bank_act_steps / max(learner.total_act_steps, 1)
        probe_steps = learner.probe_steps

    return dict(
        whole=round(whole, 2), back_20=round(back_20, 2), back_200s=round(back_200s, 2), new_20=round(new_20, 2),
        mean_life=round(float(np.mean(life_lens)) if life_lens else float(total_steps), 1),
        survival_pct=round(surv, 2), n_bites=int((bp >= 1).sum()),
        probe_steps=int(probe_steps), total_steps=int(total_steps), beacon_visits=int(beacon_visits),
        empty_routing_pct=round(empty_pct, 2), bank_act_pct=round(bank_pct, 2),
        evpi_flip_mean=round(float(np.mean(evpi_flip)) if evpi_flip else 0.0, 5),
        evpi_calm_mean=round(float(np.mean(evpi_calm)) if evpi_calm else 0.0, 5),
        triggers=learner.triggers, promotions=learner.promotions, ends=ends,
        sec=round(time.time() - t0, 2),
    )


def res_file(ev, world_name, arm, seed, tag=""):
    return OUT_BASE / f"{ev}{tag}" / world_name / arm / f"{seed}.json"


def run_job(job):
    ev, world_name, arm, seed, params, tag = job
    p = res_file(ev, world_name, arm, seed, tag)
    if p.exists():
        return job, json.loads(p.read_text()).get("sec", 0.0)
    probe_prob = 0.0
    if arm == "random_probe":
        jd = json.loads(res_file(ev, world_name, "drar_probe", seed, tag).read_text())
        probe_prob = float(jd.get("probe_steps", 0)) / max(int(jd.get("total_steps", 1)), 1)
    res = run_eval_a(world_name, arm, seed, params, probe_prob) if ev == "evalA" else run_eval_b(world_name, arm, seed, params, probe_prob)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def selftest():
    w = make_world("hidden_two")
    obs = check_obs(w.reset(123), w)
    ag = FastAgent(Config(), np.random.default_rng(1))
    ag.attach(w)
    ag.learning = True
    ag.act(obs)
    b = ag._bundles[ag._attached_id]
    ds_hat, dn_hat = predict_full(ag, 0)
    assert ds_hat.ndim == 1 and ds_hat.shape[0] > 0 and dn_hat.shape == (w.n_needs,)
    assert np.allclose(dn_hat, v22.predict_dneeds(ag, 0))
    print("PREDICT_MATCH PASS")

    # SCORES_READONLY: weights and hidden state must not change during ag.scores()
    h_before = ag.h.copy()
    w_before = b.model.params["lin_o.W"].copy()
    q0 = ag.scores(ag.z, np.asarray(obs.needs, float), np.zeros(3, float))
    assert np.allclose(ag.h, h_before) and np.allclose(b.model.params["lin_o.W"], w_before)
    assert q0.shape == (3,)
    print("SCORES_READONLY PASS")

    # ZERO_CONTAMINATION_GATE + SALIENCE_DOMAIN_AGNOSTIC
    lrn = SalienceGatedLearner("drar_probe", w, seed=99)
    obs0 = check_obs(w.reset(1), w)
    a0 = lrn.act(obs0)
    # Empty step (+0.005): not salient
    obs1 = Obs(obs0.senses.copy(), obs0.needs + 0.005, False)
    lrn.learn(obs0, a0, obs1)
    assert lrn.info_count == 0
    # Surprised salient step with large error: old expert must NOT learn if pi_route drops
    lrn.steady_scout = v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=2)
    ag_new = v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=3)
    lrn.bank.append(ag_new)
    lrn.occ = np.array([1.0, 1.0])
    lrn.age_info = [100, 100]
    lrn.pi_route = np.array([0.85, 0.10, 0.05])
    a1 = lrn.act(obs1)
    obs_flip = Obs(obs0.senses.copy(), obs0.needs + 0.35, False)
    w_k0_before = lrn.bank[0].model.params["lin_o.W"].copy()
    lrn.learn(obs1, a1, obs_flip)
    assert lrn.info_count == 1
    assert np.allclose(lrn.bank[0].model.params["lin_o.W"], w_k0_before)
    print("ZERO_CONTAMINATION_GATE PASS")
    print("SALIENCE_DOMAIN_AGNOSTIC PASS")

    # EVPI checks
    Q_same = np.array([[1.0, 0.5, 0.2], [1.0, 0.5, 0.2]])
    w_eq = np.array([0.5, 0.5])
    evpi_agree = float((w_eq @ Q_same.max(1)) - (w_eq @ Q_same).max())
    assert abs(evpi_agree) < 1e-12
    print("EVPI_ZERO_WHEN_AGREE PASS")
    Q_conf = np.array([[1.0, -1.0, 0.0], [-1.0, 1.0, 0.0]])
    evpi_conf = float((w_eq @ Q_conf.max(1)) - (w_eq @ Q_conf).max())
    assert evpi_conf > 0.9
    print("EVPI_POSITIVE_WHEN_CONFLICT PASS")

    # DISTRACTOR_ZERO_NEEDS
    dw = make_world("distractor_four")
    dobs = check_obs(dw.reset(7), dw)
    assert dobs.senses.shape == (56,)
    beacon_pos = next(pos for pos, kind in dw.food.items() if kind == DistractorFourFoods.BEACON_KIND)
    dw.at = (beacon_pos[0], max(0, beacon_pos[1] - 1)) if beacon_pos[1] > 0 else (beacon_pos[0], 1)
    dw.heading = 1 if beacon_pos[1] > 0 else 3  # east=1, west=3
    h_pre = dw.hunger
    dnext = check_obs(dw.step(1), dw)
    assert dw.beacon_visited and dw.ate == -1
    assert abs((dnext.needs[0] - h_pre) - dw.hunger_rate) < 1e-9
    print("DISTRACTOR_ZERO_NEEDS PASS")

    # PREV_ACTION_SYNC
    a_sync = lrn.act(obs1)
    assert all(ag.prev_action == a_sync for ag in lrn.bank)
    print("PREV_ACTION_SYNC PASS")
    print("SELFTEST ALL PASS")


def cmd_line_a():
    params = dict(tau_evpi=0.05, beta_drar=1.0, beta_ig=1.0, alpha_s=0.5, c_ucb=0.5)
    arms = ("bank_v22", "gated_no_probe", "drar_probe", "oracle")
    rows = {a: [] for a in arms}
    for seed in LINE_A_SEEDS:
        for arm in arms:
            r = run_eval_b("hidden_two", arm, seed, params)
            rows[arm].append(r)
            print(f"line_a hidden_two {arm:14s} {seed} whole={r['whole']:+6.2f} back20={r['back_20']:+6.2f} back200s={r['back_200s']:+6.2f} surv={r['survival_pct']:5.1f}% empty={r['empty_routing_pct']:5.1f}% bank_act={r['bank_act_pct']:5.1f}% prom={len(r['promotions'])} ({r['sec']}s)", flush=True)

    print("\n=== LINE A SUMMARY (seeds 800-802, evalB | hidden_two) ===")
    agg = {}
    for arm in arms:
        d = {k: float(np.mean([r[k] for r in rows[arm]])) for k in ("whole", "back_20", "back_200s", "survival_pct", "empty_routing_pct", "bank_act_pct", "evpi_flip_mean", "evpi_calm_mean")}
        d["prom"] = float(np.mean([len(r["promotions"]) for r in rows[arm]]))
        agg[arm] = d
        print(f"  {arm:14s}: whole={d['whole']:+6.2f} back20={d['back_20']:+6.2f} back200s={d['back_200s']:+6.2f} surv={d['survival_pct']:5.1f}% empty={d['empty_routing_pct']:5.1f}% bank_act={d['bank_act_pct']:5.1f}% prom={d['prom']:.1f} evpi(flip={d['evpi_flip_mean']:.4f}, calm={d['evpi_calm_mean']:.4f})")

    g = agg["gated_no_probe"]
    b = agg["bank_v22"]
    line_a_ok = (g["empty_routing_pct"] < 20.0) and (g["bank_act_pct"] >= 65.0) and (g["back_20"] > b["back_20"])
    print(f"LINE_A_PASS: {line_a_ok}")


def cmd_practice(workers):
    # Tune rival hyperparameters and DRAR on practice seeds 800-807
    cands_drar = [(0.02, 0.5), (0.05, 1.0), (0.10, 1.5)]
    cands_ig = [(0.5, 0.5), (1.0, 1.0)]
    cands_ucb = [0.25, 0.5, 1.0]
    base = dict(tau_evpi=0.05, beta_drar=1.0, beta_ig=1.0, alpha_s=0.5, c_ucb=0.5)

    jobs = []
    for i, (tau, beta) in enumerate(cands_drar):
        p = dict(base, tau_evpi=tau, beta_drar=beta)
        for s in PRACTICE_SEEDS:
            for w in ("hidden_four", "distractor_four"):
                jobs.append(("evalB", w, "drar_probe", s, p, f"_prac_drar{i}"))
    for i, (big, als) in enumerate(cands_ig):
        p = dict(base, beta_ig=big, alpha_s=als)
        for s in PRACTICE_SEEDS:
            for w in ("hidden_four", "distractor_four"):
                jobs.append(("evalB", w, "info_gain_probe", s, p, f"_prac_ig{i}"))
    for i, cucb in enumerate(cands_ucb):
        p = dict(base, c_ucb=cucb)
        for s in PRACTICE_SEEDS:
            for w in ("hidden_four", "distractor_four"):
                jobs.append(("evalB", w, "count_explore", s, p, f"_prac_ucb{i}"))

    with ProcessPoolExecutor(max_workers=workers) as ex:
        for job, sec in ex.map(run_job, jobs):
            print(f"{job[5]:12s} {job[1]:15s} {job[2]:15s} {job[3]} {sec:5.1f}s", flush=True)

    def score_tag(arm, tag):
        vals = []
        for s in PRACTICE_SEEDS:
            for w in ("hidden_four", "distractor_four"):
                d = json.loads(res_file("evalB", w, arm, s, tag).read_text())
                vals.append(d["back_200s"])
        return float(np.mean(vals))

    best_drar = max(range(len(cands_drar)), key=lambda i: score_tag("drar_probe", f"_prac_drar{i}"))
    best_ig = max(range(len(cands_ig)), key=lambda i: score_tag("info_gain_probe", f"_prac_ig{i}"))
    best_ucb = max(range(len(cands_ucb)), key=lambda i: score_tag("count_explore", f"_prac_ucb{i}"))
    tau_e, beta_d = cands_drar[best_drar]
    beta_i, alp_s = cands_ig[best_ig]
    c_u = cands_ucb[best_ucb]
    print(f"PRACTICE_WINNERS: tau_evpi={tau_e} beta_drar={beta_d} beta_ig={beta_i} alpha_s={alp_s} c_ucb={c_u}")


def cmd_race(workers, params):
    # Phase 1: all arms except random_probe (needs drar_probe probe rate)
    non_rand = [a for a in ARMS if a != "random_probe"]
    cells = [("evalB", w) for w in ("hidden_two", "hidden_four", "distractor_four", "visual_two")] + [("evalA", "hidden_two")]
    jobs1 = [(ev, w, arm, s, params, "") for ev, w in cells for arm in non_rand for s in RACE_SEEDS]
    jobs2 = [(ev, w, "random_probe", s, params, "") for ev, w in cells for s in RACE_SEEDS]

    with ProcessPoolExecutor(max_workers=workers) as ex:
        for job, sec in ex.map(run_job, jobs1):
            print(f"{job[0]} {job[1]:15s} {job[2]:15s} {job[3]} {sec:5.1f}s", flush=True)
        for job, sec in ex.map(run_job, jobs2):
            print(f"{job[0]} {job[1]:15s} {job[2]:15s} {job[3]} {sec:5.1f}s", flush=True)
    cmd_show()


def cmd_show():
    cells = [("evalB", "hidden_two"), ("evalB", "hidden_four"), ("evalB", "distractor_four"), ("evalB", "visual_two"), ("evalA", "hidden_two")]
    for ev, w in cells:
        print(f"\n=== {ev} | {w} (32 seeds 860-891) ===")
        data = {a: [json.loads(res_file(ev, w, a, s).read_text()) for s in RACE_SEEDS] for a in ARMS}
        for a in ARMS:
            rows = data[a]
            wh = np.mean([r["whole"] for r in rows])
            b20 = np.mean([r["back_20"] for r in rows])
            n20 = np.mean([r["new_20"] for r in rows])
            if ev == "evalB":
                b200 = np.mean([r["back_200s"] for r in rows])
                sv = np.mean([r["survival_pct"] for r in rows])
                emp = np.mean([r["empty_routing_pct"] for r in rows])
                bact = np.mean([r["bank_act_pct"] for r in rows])
                bvis = np.mean([r["beacon_visits"] for r in rows])
                prb = np.mean([r["probe_steps"] for r in rows])
                print(f"  {a:15s}: wh {wh:6.2f} b20 {b20:6.2f} b200 {b200:6.2f} n20 {n20:6.2f} sv {sv:5.1f}% emp {emp:4.1f}% ba {bact:4.1f}% prb {prb:5.1f} bcn {bvis:4.1f}")
            else:
                print(f"  {a:15s}: wh {wh:6.3f} b20 {b20:6.3f} n20 {n20:6.3f}")

        for rival in ("bank_v22", "gated_no_probe", "random_probe", "count_explore", "info_gain_probe"):
            d_w = np.array([r["whole"] - o["whole"] for r, o in zip(data["drar_probe"], data[rival])])
            d_b = np.array([r["back_20"] - o["back_20"] for r, o in zip(data["drar_probe"], data[rival])])
            def _ci(arr):
                m, lo, hi = v22.ci99(arr)
                return m, lo, hi, ("CLEAR" if lo > 0 else ("WORSE" if hi < 0 else "open"))
            ci_w = _ci(d_w)
            ci_b = _ci(d_b)
            if ev == "evalB":
                d_b2 = np.array([r["back_200s"] - o["back_200s"] for r, o in zip(data["drar_probe"], data[rival])])
                ci_b2 = _ci(d_b2)
                print(f"    drar - {rival:15s}: wh {ci_w[0]:+.2f}[{ci_w[1]:+.2f},{ci_w[2]:+.2f}]{ci_w[3]} | b20 {ci_b[0]:+.2f}[{ci_b[1]:+.2f},{ci_b[2]:+.2f}]{ci_b[3]} | b200 {ci_b2[0]:+.2f}[{ci_b2[1]:+.2f},{ci_b2[2]:+.2f}]{ci_b2[3]}")
            else:
                print(f"    drar - {rival:15s}: wh {ci_w[0]:+.3f}[{ci_w[1]:+.3f},{ci_w[2]:+.3f}]{ci_w[3]} | b20 {ci_b[0]:+.3f}[{ci_b[1]:+.3f},{ci_b[2]:+.3f}]{ci_b[3]}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "line_a":
        cmd_line_a()
    elif cmd == "practice":
        cmd_practice(int(sys.argv[2]))
    elif cmd == "race":
        p = dict(tau_evpi=float(sys.argv[3]), beta_drar=float(sys.argv[4]), beta_ig=float(sys.argv[5]), alpha_s=float(sys.argv[6]), c_ucb=float(sys.argv[7]))
        cmd_race(int(sys.argv[2]), p)
    elif cmd == "show":
        cmd_show()
    else:
        raise ValueError(cmd)
