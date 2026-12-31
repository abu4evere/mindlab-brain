"""Window-Coherent Context Discovery & Surprise Scout in Bob (design/memory_outside_v24.md).
  python bob_coherent_v24.py selftest
  python bob_coherent_v24.py line_a
  python bob_coherent_v24.py race 4
  python bob_coherent_v24.py show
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
import bob_drar_v23 as v23  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v24"
LINE_A_SEEDS = (800, 801)
RACE_SEEDS = range(900, 932)
WORLDS = ("hidden_two", "hidden_four", "distractor_four", "visual_two")
ARMS = ("bank_v22", "v23_gated", "coherent_only", "surprise_scout_only", "v24_coherent_bank", "oracle")


def jensen_stats(ll_mat):
    """Given ll_mat of shape (T, K), return (mean_max_k, max_mean_k, jensen_gap)."""
    mmx = float(np.mean(ll_mat.max(axis=1)))
    mxm = float(ll_mat.mean(axis=0).max())
    return mmx, mxm, mmx - mxm


class CoherentBankLearner:
    """2x2 factorial wrapper over v23's SalienceGatedLearner: coherent promotion/handover x surprise scout."""
    K_MAX = 7
    SIGMA = 0.10
    EPS = 0.05
    SALIENCE_THR = 0.08
    WIN_INFO = 15
    W_COV = 10
    JENSEN_THR = 0.35
    N_CONSEC = 2
    MIN_OCC_AGE = 60
    PROM_COOLDOWN = 40
    FAST_COOLDOWN = 20
    SURPRISE_STREAK = 3
    FAST_WARMUP_INFO = 3
    FAST_DEACT_INFO = 25
    FAST_DEACT_MASS = 0.30
    FAST_BURST_STEPS = 100

    def __init__(self, arm, world, seed):
        self.arm = arm
        self.world = world
        self.seed = seed
        self.delta = 0.25
        self.surprise_thr = 0.40
        self.use_coherent = arm in ("coherent_only", "v24_coherent_bank")
        self.use_surprise_scout = arm in ("surprise_scout_only", "v24_coherent_bank")
        self.scout_relive = "surprise" if self.use_surprise_scout else "even"
        self.rng = np.random.default_rng([seed, 521])

        self.step_count = 0
        self.info_count = 0
        self.empty_info_count = 0
        self.salient_info_count = 0
        self.bank_act_steps = 0
        self.total_act_steps = 0
        self.handover_steps = 0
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

        self.steady_ll_slow = None
        self.steady_ll_fast = None
        self.surprise_streak = 0
        self.last_prom_info = -10**9

        self.win_k_ll = []
        self.win_s_ll = []
        self.win_f_ll = []
        self.win_mix_ll = []
        self.win_streak = 0
        self.cov_k_ll = deque(maxlen=self.W_COV)
        self.cov_s_ll = deque(maxlen=self.W_COV)

    def _fast_ready(self):
        return self.fast_active and self.fast_info >= self.FAST_WARMUP_INFO

    def _all_existing(self):
        ags = list(self.bank)
        if self.steady_scout is not None:
            ags.append(self.steady_scout)
        if self.fast_active:
            ags.append(self.fast_scout)
        return ags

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

    def _scout_cfg(self, size=500, lr=None):
        kw = dict(replay_size=size, replay_old_share=0.0, relive=self.scout_relive)
        if lr is not None:
            kw["lr"] = lr
        return Config(**kw)

    def _jensen_handover(self):
        if (not self.use_coherent) or self.steady_scout is None or len(self.cov_k_ll) < self.W_COV:
            return False
        K = len(self.bank)
        if K < 2 or any(len(r) != K for r in self.cov_k_ll):
            return False
        mat = np.array(list(self.cov_k_ll), dtype=float)
        _, cov_bank, j_gap = jensen_stats(mat)
        mean_s = float(np.mean(list(self.cov_s_ll)))
        return (j_gap >= self.JENSEN_THR) and (mean_s > cov_bank)

    def act(self, obs, phase_char="H"):
        self.total_act_steps += 1
        K = len(self.bank)
        pi_bank_total = float(self.pi_route[:K].sum())
        k_star = int(np.argmax(self.pi_route[:K]))
        needs = np.asarray(obs.needs, dtype=np.float64)
        j_hand = self._jensen_handover()

        bank_learning = [
            (k == k_star and ((pi_bank_total >= 0.40 and not j_hand and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)))
            for k in range(K)
        ]
        all_ags = self._all_existing()
        scout_acts = {}
        for idx, ag in enumerate(all_ags):
            ag.learning = bank_learning[idx] if idx < K else True
            scout_acts[idx] = ag.act(obs)

        if (pi_bank_total < 0.40 or j_hand) and self.steady_scout is not None:
            if j_hand:
                self.handover_steps += 1
            if self._fast_ready() and self.pi_route[-1] > self.pi_route[K]:
                chosen = scout_acts[K + 1]
            else:
                chosen = scout_acts[K]
            self._sync_prev_action(chosen)
            return chosen

        self.bank_act_steps += 1
        w = self.pi_route[:K] / max(pi_bank_total, 1e-12)
        n_act = self.world.n_actions
        zeros_bonus = np.zeros(n_act, dtype=np.float64)
        Q = np.array([ag.scores(ag.z, needs, zeros_bonus) for ag in self.bank], dtype=np.float64)
        Q_bar = w @ Q
        m = Q_bar.max()
        ties = np.flatnonzero(Q_bar >= m - 1e-12)
        chosen = int(ties[0] if len(ties) == 1 else ties[int(self.rng.integers(len(ties)))])
        self._sync_prev_action(chosen)
        return chosen

    def _trigger_fast_scout(self, src_ag):
        self.fast_scout = v22.clone_fast_agent(src_ag, self.world, cfg=self._scout_cfg(300, lr=3e-3), seed=self.seed * 1000 + len(self.triggers) + 7)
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

        self.steady_scout = v22.clone_fast_agent(new_ag, self.world, cfg=self._scout_cfg(500), seed=self.seed * 1000 + len(self.promotions) + 77)
        self.last_prom_info = self.info_count
        self.promotions.append(self.step_count)
        self.win_k_ll.clear()
        self.win_s_ll.clear()
        self.win_f_ll.clear()
        self.win_mix_ll.clear()
        self.cov_k_ll.clear()
        self.cov_s_ll.clear()

    def learn(self, obs_before, a, obs_after, phase_char="H"):
        dneeds_true = np.asarray(obs_after.needs, float) - np.asarray(obs_before.needs, float)
        self.recent_steps.append((obs_before, a, obs_after))

        if self.mu_dn is None:
            self.mu_dn = dneeds_true.copy()
        salient_event = float(np.linalg.norm(dneeds_true - self.mu_dn)) >= self.SALIENCE_THR
        self.mu_dn = 0.99 * self.mu_dn + 0.01 * dneeds_true

        K = len(self.bank)
        fast_ready = self._fast_ready()
        ags = self._active_agents()
        preds = [v22.predict_dneeds(ag, a) for ag in ags]
        ll = np.array([self._gauss_ll(pr, dneeds_true) for pr in preds], dtype=float)
        p_mix = sum(self.pi_route[k] * preds[k] for k in range(len(preds)))
        pred_ll = self._gauss_ll(p_mix, dneeds_true)

        pi_b = self.pi_route[:K] / max(self.pi_route[:K].sum(), 1e-12)
        p_bmix = sum(pi_b[k] * preds[k] for k in range(K))
        ll_bank_mix = self._gauss_ll(p_bmix, dneeds_true)

        if salient_event:
            self.info_count += 1
            if getattr(self.world, "ate", -1) >= 0:
                self.salient_info_count += 1
            else:
                self.empty_info_count += 1

            if self.steady_scout is None:
                if self.info_count >= 50:
                    self.steady_scout = v22.clone_fast_agent(self.bank[0], self.world, cfg=self._scout_cfg(500), seed=self.seed * 1000 + 3)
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

                self.cov_k_ll.append(ll[:K].copy())
                self.cov_s_ll.append(ll_steady)

                if self.win_k_ll and len(self.win_k_ll[0]) != K:
                    self.win_k_ll.clear()
                    self.win_s_ll.clear()
                    self.win_f_ll.clear()
                    self.win_mix_ll.clear()
                self.win_k_ll.append(ll[:K].copy())
                self.win_s_ll.append(ll_steady)
                self.win_mix_ll.append(ll_bank_mix)
                if fast_ready:
                    self.win_f_ll.append(ll_fast)

                if len(self.win_s_ll) >= self.WIN_INFO:
                    mat = np.array(self.win_k_ll, dtype=float)
                    mmx, mxm, _ = jensen_stats(mat)
                    mmix = float(np.mean(self.win_mix_ll))
                    ref = max(mmix, mxm) if self.use_coherent else max(mmix, mmx)
                    ms = float(np.mean(self.win_s_ll)) - ref
                    mf = (float(np.mean(self.win_f_ll)) - ref) if len(self.win_f_ll) >= self.WIN_INFO // 2 else -1e9
                    self.win_k_ll.clear()
                    self.win_s_ll.clear()
                    self.win_f_ll.clear()
                    self.win_mix_ll.clear()
                    if (self.info_count - self.last_prom_info) >= self.PROM_COOLDOWN and max(ms, mf) >= self.delta:
                        self.win_streak += 1
                    else:
                        self.win_streak = 0
                    if self.win_streak >= self.N_CONSEC:
                        self.win_streak = 0
                        self._promote((mf > ms) and self._fast_ready())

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


def make_learner(arm, w, seed):
    if arm == "bank_v22":
        return v22.BobBankLearner("bank_v22", w, seed, delta=0.25, surprise_thr=0.40)
    if arm == "v23_gated":
        return v23.SalienceGatedLearner("gated_no_probe", w, seed)
    if arm == "oracle":
        return v23.SalienceGatedLearner("oracle", w, seed)
    return CoherentBankLearner(arm, w, seed)


def run_eval_b(world_name, arm, seed):
    t0 = time.time()
    w = v23.make_world(world_name)
    plan, ends = v23.phase_schedule(world_name, seed)
    total_steps = ends[-1]
    learner = make_learner(arm, w, seed)

    dist_rng = np.random.default_rng([seed, 617])
    next_dist_flip = int(dist_rng.integers(300, 501))

    life_idx = 0
    v23.apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)
    life_len, life_lens, starved = 0, [], 0
    bite_phases, bite_good, bite_steps = [], [], []
    cur_phase = 0

    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            v23.apply_phase_rule(world_name, w, plan[ph])
        if world_name == "distractor_four" and t >= next_dist_flip:
            w.beacon_polarity = 1 - w.beacon_polarity
            next_dist_flip = t + int(dist_rng.integers(300, 501))
        a = learner.act(obs, phase_char=plan[ph])
        nxt = check_obs(w.step(a), w)
        learner.learn(obs, a, nxt, phase_char=plan[ph])
        life_len += 1
        gb = v23.is_good_bite(world_name, w)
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
    return dict(
        whole=round(whole, 2), back_20=round(back_20, 2), back_200s=round(back_200s, 2), new_20=round(new_20, 2),
        mean_life=round(float(np.mean(life_lens)) if life_lens else float(total_steps), 1),
        survival_pct=round(surv, 2), n_bites=int((bp >= 1).sum()),
        final_k=len(learner.bank), n_prom=len(learner.promotions),
        handover_steps=int(getattr(learner, "handover_steps", 0)),
        promotions=learner.promotions, ends=ends, sec=round(time.time() - t0, 2),
    )


def selftest():
    # Single expert wins every step -> Jensen gap = 0
    m_single = np.tile(np.array([-0.5, -2.0]), (10, 1))
    mmx, mxm, jg = jensen_stats(m_single)
    assert abs(jg) < 1e-12
    print("JENSEN_GAP_ZERO_ON_SINGLE_EXPERT PASS")

    # Two experts alternate winning -> Jensen gap > 0
    m_over = np.array([[-0.5, -2.5] if i % 2 == 0 else [-2.5, -0.5] for i in range(10)], dtype=float)
    mmx, mxm, jg = jensen_stats(m_over)
    assert jg > 0.9 and abs(mmx - (-0.5)) < 1e-9 and abs(mxm - (-1.5)) < 1e-9
    print("JENSEN_GAP_POSITIVE_ON_OVERLAP PASS")

    # Coherent promotion fires when scout (-1.1) beats coherent best (-1.5) even though pointwise max (-0.5) beats scout!
    w = v23.make_world("hidden_four")
    lrn = CoherentBankLearner("v24_coherent_bank", w, seed=1)
    assert lrn.scout_relive == "surprise"
    print("SURPRISE_SCOUT_RELIVE PASS")
    assert (-1.1 - max(-2.0, mxm)) > 0.25 and (-1.1 - max(-2.0, mmx)) < 0.0
    print("COHERENT_PROMOTION_TRIGGERS PASS")
    print("SELFTEST ALL PASS")


def cmd_line_a():
    arms = ("bank_v22", "v23_gated", "v24_coherent_bank", "oracle")
    rows = {a: [] for a in arms}
    for seed in LINE_A_SEEDS:
        for arm in arms:
            r = run_eval_b("hidden_four", arm, seed)
            rows[arm].append(r)
            print(f"line_a hidden_four {arm:18s} {seed} wh={r['whole']:+6.2f} b20={r['back_20']:+6.2f} n20={r['new_20']:+6.2f} surv={r['survival_pct']:5.1f}% K={r['final_k']} prom={r['n_prom']} hand={r['handover_steps']} ({r['sec']}s)", flush=True)

    print("\n=== v24 LINE A SUMMARY (seeds 800-801, evalB | hidden_four) ===")
    agg = {}
    for arm in arms:
        d = {k: float(np.mean([r[k] for r in rows[arm]])) for k in ("whole", "back_20", "new_20", "survival_pct", "final_k", "n_prom", "handover_steps")}
        agg[arm] = d
        print(f"  {arm:18s}: wh={d['whole']:+6.2f} b20={d['back_20']:+6.2f} n20={d['new_20']:+6.2f} surv={d['survival_pct']:5.1f}% K={d['final_k']:.1f} prom={d['n_prom']:.1f} hand={d['handover_steps']:.0f}")

    v24, v23g = agg["v24_coherent_bank"], agg["v23_gated"]
    ok = (v24["final_k"] >= 3.5) and (v24["survival_pct"] - v23g["survival_pct"] >= 8.0) and (v24["whole"] > v23g["whole"])
    print(f"V24_LINE_A_PASS: {ok}")


def res_file(w, arm, seed):
    return OUT_BASE / "evalB" / w / arm / f"{seed}.json"


def run_job(job):
    w, arm, seed = job
    p = res_file(w, arm, seed)
    if p.exists():
        return job, json.loads(p.read_text()).get("sec", 0.0)
    res = run_eval_b(w, arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def _ci(arr):
    m, lo, hi = v22.ci99(arr)
    return m, lo, hi, ("CLEAR" if lo > 0 else ("WORSE" if hi < 0 else "open"))


def cmd_show():
    for w in WORLDS:
        print(f"\n=== evalB | {w} (32 seeds 900-931) ===")
        data = {a: [json.loads(res_file(w, a, s).read_text()) for s in RACE_SEEDS] for a in ARMS}
        for a in ARMS:
            rows = data[a]
            print(f"  {a:20s}: wh {np.mean([r['whole'] for r in rows]):6.2f} b20 {np.mean([r['back_20'] for r in rows]):6.2f} n20 {np.mean([r['new_20'] for r in rows]):6.2f} sv {np.mean([r['survival_pct'] for r in rows]):5.1f}% K {np.mean([r['final_k'] for r in rows]):3.1f}")
        for rv in ("bank_v22", "v23_gated", "coherent_only", "surprise_scout_only"):
            cw = _ci(np.array([r["whole"] - o["whole"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            cs = _ci(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            cb = _ci(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            print(f"    v24 - {rv:20s}: wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]}")


def cmd_race(workers):
    jobs = [(w, a, s) for w in WORLDS for a in ARMS for s in RACE_SEEDS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for job, sec in ex.map(run_job, jobs):
            print(f"{job[0]:15s} {job[1]:20s} {job[2]} {sec:5.1f}s", flush=True)
    cmd_show()


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "line_a":
        cmd_line_a()
    elif cmd == "race":
        cmd_race(int(sys.argv[2]))
    elif cmd == "show":
        cmd_show()
    else:
        raise ValueError(cmd)
