"""Sparse Dual-Speed Bayesian Context Bank (design/memory_outside_v20.md).
  python bank_v20.py selftest
  python bank_v20.py practice_all 4
  EYES= | self | blind python bank_v20.py race 4
  EYES= | self | blind python bank_v20.py show
  python bank_v20.py insects_race 4
  python bank_v20.py insects_show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

try:
    import sklearn.datasets  # noqa: F401
except ImportError:
    sys.modules["sklearn"] = types.ModuleType("sklearn")
    _ds = types.ModuleType("sklearn.datasets")
    _ds.load_digits = lambda: None
    sys.modules["sklearn.datasets"] = _ds

import bank_v19 as B19  # noqa: E402
import calm  # noqa: E402
import clean_v17 as V17  # noqa: E402
import insects as I  # noqa: E402
import numpy as np  # noqa: E402
import rivals as R  # noqa: E402
from ask import Net  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / "output" / "outside_v20"
INSECTS_OUT = ROOT / "output" / "outside_v20_insects"
V19_OUT = ROOT / "output" / "outside_v19"
V18_INSECTS = ROOT / "output" / "outside_v18_insects" / I.RACE

WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, OLD, LAST, LOOK = R.NEW, R.OLD, R.LAST, R.LOOK
PRACTICE_SEEDS = range(920, 924)
RACE_SEEDS = range(700, 708)
INSECTS_RACE_SEEDS = range(1400, 1408)
NAMES = V17.NAMES

CIFAR_RACE_WAYS = ("long", "swapfair", "recent_best", "together", "scouts_only_v20", "bank_v20")
INSECTS_RACE_WAYS = ("long", "plain", "recent", "recent_twice", "together", "scouts_only_v20", "bank_v20")


def eyes_tag():
    return calm.HOME.name


def cifar_file(world, way, seed, base=OUT_BASE):
    return base / eyes_tag() / world / way / f"{seed}.json"


def cifar_probs_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}_probs.npz"


def insects_file(stream_name, way, seed):
    p = INSECTS_OUT / stream_name / way / f"{seed}.npz"
    if not p.exists() and stream_name == I.RACE and way in ("long", "plain", "recent"):
        p18 = V18_INSECTS / way / f"{seed}.npz"
        if p18.exists():
            return p18
    return p


class SparseDualBankLearner(B19.DualBankLearner):
    """DualBankLearner with sparse sustained-surprise trigger + cooldown + capped burst."""
    EMA_FAST_ALPHA = 0.15
    SURPRISE_STREAK = 5
    TRIGGER_COOLDOWN = 80
    FAST_BURST_STEPS = 25
    FAST_BURST_M = 6
    FAST_DEACT_STEPS = 80
    FAST_DEACT_MASS = 0.30
    PI_STEADY_THR = 0.70

    def __init__(self, way, start_rng, relive_rng, d_in, n_classes, eps=0.02, delta=0.15, scout_win=20, dtype=np.float32, chance_classes=None):
        base_way = "scouts_only" if way == "scouts_only_v20" else "bank_dual"
        super().__init__(base_way, start_rng, relive_rng, d_in, n_classes, eps=eps, delta=delta, scout_win=scout_win, dtype=dtype, chance_classes=chance_classes)
        self.v20_way = way
        self.recent_clean = B19.RingBuffer(12, d_in, dtype)
        self.surprise_streak = 0
        self.fast_surprise_streak = 0
        self.last_fast_trigger_t = -10**9

    def _train_fast_scout(self, x1, y1):
        m_steps = self.FAST_BURST_M if self.fast_steps <= self.FAST_BURST_STEPS else 1
        for sub in range(m_steps):
            bn = self.fast_scout.buf.n
            if sub == 0:
                if bn >= 2:
                    m_old = min(OLD, bn)
                    bx, by = self.fast_scout.buf.sample(self.relive, m_old)
                    x = np.vstack([x1, bx])
                    y = np.append(y1, by)
                    w = np.append(np.full(len(y1), 0.5 / len(y1)), np.full(m_old, 0.5 / m_old))
                else:
                    x, y, w = x1, y1, np.full(len(y1), 1.0 / len(y1))
            else:
                m_old = min(OLD, bn)
                x, y = self.fast_scout.buf.sample(self.relive, m_old)
                w = np.full(m_old, 1.0 / m_old)
            self.fast_scout.learn_reg(
                x, y, w,
                lr_trunk=1e-3, lr_head=4e-3,
                wd_trunk=2e-3, wd_head=1e-2,
                anchor_P=self.fast_anchor_P,
            )
            self.total_grad_steps += 1

    def _trigger_fast_scout(self, source_ctx):
        super()._trigger_fast_scout(source_ctx)
        self.last_fast_trigger_t = self.t
        self.surprise_streak = 0
        self.fast_surprise_streak = 0

    def step(self, x1, y1):
        idx_y = np.arange(len(y1))
        P_mix = self.probs(x1)
        self.nll_sum += float(-np.log(np.maximum(P_mix[idx_y, y1], 0.01)).sum())

        self.last_200.add_batch(x1, y1)
        self.recent_clean.add_batch(x1, y1)

        if self.k_max == 0:
            models = self._active_models()
            P_list = [m.probs(x1) for m in models]
            ll = np.array([np.log(np.maximum(Pk[idx_y, y1], 0.01)).sum() for Pk in P_list], dtype=float)
            cur_steady_ll = float(ll[0] / len(y1))

            if self.pred_half is not None:
                fade = 0.5 ** (len(y1) / self.pred_half)
                self.log_w = fade * self.log_w + ll
                self.log_w -= self.log_w.max()

            if not hasattr(self, "steady_ll_slow"):
                self.steady_ll_slow = cur_steady_ll
                self.steady_ll_fast = cur_steady_ll
            else:
                w_pred = self._pred_weights()
                if (not self._fast_ready()) or w_pred[0] >= 0.50:
                    self.steady_ll_slow = 0.99 * self.steady_ll_slow + 0.01 * cur_steady_ll
                self.steady_ll_fast = (1.0 - self.EMA_FAST_ALPHA) * self.steady_ll_fast + self.EMA_FAST_ALPHA * cur_steady_ll

            self.steady_scout.buf.add_batch(x1, y1)
            self._train_ctx(self.steady_scout, x1, y1, min_buf=2)

            cooldown_ok = (self.t - self.last_fast_trigger_t) >= self.TRIGGER_COOLDOWN
            if self.fast_active:
                self.fast_scout.buf.add_batch(x1, y1)
                self._train_fast_scout(x1, y1)
                self.fast_steps += 1
                if self.fast_steps == self.WARMUP_STEPS:
                    self.log_w = np.append(self.log_w, self.log_w.max() + np.log(self.eps))
                elif self.fast_steps > self.WARMUP_STEPS:
                    cur_f_ll = float(ll[-1] / len(y1))
                    if self.fast_ll_slow is None:
                        self.fast_ll_slow = cur_f_ll
                        self.fast_ll_fast = cur_f_ll
                    else:
                        self.fast_ll_slow = 0.98 * self.fast_ll_slow + 0.02 * cur_f_ll
                        self.fast_ll_fast = (1.0 - self.EMA_FAST_ALPHA) * self.fast_ll_fast + self.EMA_FAST_ALPHA * cur_f_ll
                    if self.fast_ll_slow - self.fast_ll_fast >= self.SURPRISE_THR:
                        self.fast_surprise_streak += 1
                    else:
                        self.fast_surprise_streak = 0

                w_pred = self._pred_weights()
                if self._fast_ready() and w_pred[0] > 0.90:
                    self.fast_calm_streak += 1
                else:
                    self.fast_calm_streak = 0

                if self.fast_calm_streak >= 30 or (self._fast_ready() and self.fast_steps >= self.FAST_DEACT_STEPS and w_pred[-1] < self.FAST_DEACT_MASS):
                    self._deactivate_fast_scout()
                elif self.fast_steps >= self.FAST_DEACT_STEPS and cooldown_ok and self.fast_surprise_streak >= self.SURPRISE_STREAK:
                    self._deactivate_fast_scout()
                    self._trigger_fast_scout(self.steady_scout)
            else:
                if self.seen >= 200 and (self.steady_ll_slow - self.steady_ll_fast >= self.SURPRISE_THR):
                    self.surprise_streak += 1
                else:
                    self.surprise_streak = 0
                if self.seen >= 200 and cooldown_ok and self.surprise_streak >= self.SURPRISE_STREAK:
                    self._trigger_fast_scout(self.steady_scout)

            self.seen += len(y1)
            self.t += 1
            return

        if self.steady_scout is None:
            self.bank[0].buf.add_batch(x1, y1)
            self._train_ctx(self.bank[0], x1, y1, min_buf=32)
            self.age[0] += 1
            self.seen += len(y1)
            self.t += 1
            if self.seen >= 200:
                self.steady_scout = self.bank[0].clone(fresh_adam=True, buf=B19.RingBuffer(self.scout_win, self.d_in, self.dtype))
                self.pi_route = np.array([1.0 - self.eps, self.eps], dtype=float)
                self.log_w = np.log(np.maximum(self.pi_route, 1e-12))
            return

        K = len(self.bank)
        fast_ready = self._fast_ready()
        models = self._active_models()
        P_list = [m.probs(x1) for m in models]
        ll = np.array([np.log(np.maximum(Pk[idx_y, y1], 0.01)).sum() for Pk in P_list], dtype=float)

        pi_bank = self.pi_route[:K]
        pi_bank_norm = pi_bank / max(pi_bank.sum(), 1e-12)
        P_bank_mix = np.zeros_like(P_list[0])
        for k in range(K):
            P_bank_mix += pi_bank_norm[k] * P_list[k]
        ll_bank_mix = float(np.log(np.maximum(P_bank_mix[idx_y, y1], 0.01)).sum())
        ll_bank_best = float(np.max(ll[:K]))
        ll_steady = float(ll[K])
        ll_fast = float(ll[-1]) if fast_ready else -1e9

        prior = (1.0 - self.eps) * self.pi_route + self.eps / len(self.pi_route)
        log_post = np.log(np.maximum(prior, 1e-12)) + ll
        log_post -= log_post.max()
        self.pi_route = np.exp(log_post)
        self.pi_route /= self.pi_route.sum()

        self.occ = 0.9995 * self.occ + self.pi_route[:K]
        for k in range(K):
            self.age[k] += 1

        k_star = int(np.argmax(self.pi_route[:K]))
        if self.pi_route[k_star] >= 0.50:
            self._train_ctx(self.bank[k_star], x1, y1, min_buf=32)

        self.stage.append((self.t, x1, y1, k_star))
        if self.stage[0][0] <= self.t - self.DELAY:
            _, x_old, y_old, k_old = self.stage.popleft()
            if k_old < K and k_star == k_old and self.pi_route[k_star] >= 0.80:
                self.bank[k_old].buf.add_batch(x_old, y_old)

        self.steady_scout.buf.add_batch(x1, y1)
        self._train_ctx(self.steady_scout, x1, y1, min_buf=2)

        cur_bank_ll = ll_bank_mix / len(y1)
        if self.bank_ll_slow is None:
            self.bank_ll_slow = cur_bank_ll
            self.bank_ll_fast = cur_bank_ll
        else:
            if self.pi_route[k_star] >= 0.50:
                self.bank_ll_slow = 0.99 * self.bank_ll_slow + 0.01 * cur_bank_ll
            self.bank_ll_fast = (1.0 - self.EMA_FAST_ALPHA) * self.bank_ll_fast + self.EMA_FAST_ALPHA * cur_bank_ll

        cooldown_ok = (self.t - self.last_fast_trigger_t) >= self.TRIGGER_COOLDOWN
        if self.fast_active:
            self.fast_scout.buf.add_batch(x1, y1)
            self._train_fast_scout(x1, y1)
            self.fast_steps += 1
            if self.fast_steps == self.WARMUP_STEPS:
                self.pi_route *= (1.0 - self.eps)
                self.pi_route = np.append(self.pi_route, self.eps)
                self.log_w = np.append(self.log_w, self.log_w.max() + np.log(self.eps))
            elif self.fast_steps > self.WARMUP_STEPS:
                cur_f_ll = ll_fast / len(y1)
                if self.fast_ll_slow is None:
                    self.fast_ll_slow = cur_f_ll
                    self.fast_ll_fast = cur_f_ll
                else:
                    self.fast_ll_slow = 0.98 * self.fast_ll_slow + 0.02 * cur_f_ll
                    self.fast_ll_fast = (1.0 - self.EMA_FAST_ALPHA) * self.fast_ll_fast + self.EMA_FAST_ALPHA * cur_f_ll
                if self.fast_ll_slow - self.fast_ll_fast >= self.SURPRISE_THR:
                    self.fast_surprise_streak += 1
                else:
                    self.fast_surprise_streak = 0

            if self.pi_route[k_star] > 0.90:
                self.fast_calm_streak += 1
            else:
                self.fast_calm_streak = 0

            if self.fast_calm_streak >= 30 or (self._fast_ready() and self.fast_steps >= self.FAST_DEACT_STEPS and self.pi_route[-1] < self.FAST_DEACT_MASS):
                self._deactivate_fast_scout()
            elif self.fast_steps >= self.FAST_DEACT_STEPS and cooldown_ok and self.fast_surprise_streak >= self.SURPRISE_STREAK:
                self._deactivate_fast_scout()
                self._trigger_fast_scout(self.bank[k_star])
        else:
            surprised = (self.bank_ll_slow - self.bank_ll_fast >= self.SURPRISE_THR) or (self.pi_route[K] >= self.PI_STEADY_THR)
            if surprised:
                self.surprise_streak += 1
            else:
                self.surprise_streak = 0
            if cooldown_ok and self.surprise_streak >= self.SURPRISE_STREAK:
                self._trigger_fast_scout(self.bank[k_star])

        adv_steady = (ll_steady - ll_bank_mix) / len(y1)
        self.ema_adv = 0.95 * self.ema_adv + 0.05 * adv_steady
        if self.pi_route[k_star] > 0.90 and self.ema_adv < 0.0:
            self.reanchor_streak += 1
        else:
            self.reanchor_streak = 0

        if self.reanchor_streak >= 50:
            old_buf = self.steady_scout.buf
            self.steady_scout = self.bank[k_star].clone(fresh_adam=False, buf=old_buf)
            self.reanchor_streak = 0
            self.win_streak = 0
            self.win_steady_advs.clear()
            self.win_fast_advs.clear()
            self.win_steady_lls.clear()
            self.win_fast_lls.clear()
            if self.pi_route[K] > self.eps:
                diff = self.pi_route[K] - self.eps
                self.pi_route[K] = self.eps
                self.pi_route[:K] += diff * (self.pi_route[:K] / max(self.pi_route[:K].sum(), 1e-12))

        ref_ll = max(ll_bank_mix, ll_bank_best)
        self.win_steady_advs.append((ll_steady - ref_ll) / len(y1))
        self.win_steady_lls.append(ll_steady / len(y1))
        if fast_ready:
            self.win_fast_advs.append((ll_fast - ref_ll) / len(y1))
            self.win_fast_lls.append(ll_fast / len(y1))

        if len(self.win_steady_advs) >= self.win_steps:
            m_s_adv = float(np.mean(self.win_steady_advs))
            m_s_ll = float(np.mean(self.win_steady_lls))
            m_f_adv = float(np.mean(self.win_fast_advs)) if len(self.win_fast_advs) >= self.win_steps // 2 else -1e9
            m_f_ll = float(np.mean(self.win_fast_lls)) if len(self.win_fast_lls) >= self.win_steps // 2 else -1e9
            self.win_steady_advs.clear()
            self.win_steady_lls.clear()
            self.win_fast_advs.clear()
            self.win_fast_lls.clear()

            best_adv = max(m_s_adv, m_f_adv)
            best_ll = m_f_ll if m_f_adv > m_s_adv else m_s_ll
            chance_floor = -np.log(self.chance_classes) + 0.20
            prom_ok = (self.t - self.last_prom_t) >= self.prom_cooldown
            if prom_ok and best_adv >= self.delta and best_ll > chance_floor:
                self.win_streak += 1
            else:
                self.win_streak = 0

            if self.win_streak >= self.n_consec:
                self.win_streak = 0
                use_fast_winner = (m_f_adv > m_s_adv) and self._fast_ready()
                self._promote(k_star, use_fast_winner)

        self.seen += len(y1)
        self.t += 1


def cifar_v20_life(world, way, seed):
    t0 = time.time()
    z = np.load(calm.HOME / f"seen_{seed}.npz")
    dice, start, relive = (np.random.default_rng([seed, k, 2]) for k in range(3))
    others = np.random.default_rng([seed, 7, 2])
    order = dice.permutation(len(z["data"]))
    X, y = z["data"][order] / 16, z["target"][order]
    names = {"H": np.arange(10)}
    for k in "ABC":
        five = dice.permutation(10)[:5] if k == "A" else others.permutation(10)[:5]
        names[k] = np.arange(10)
        names[k][five] = np.roll(five, 1)
    plan = PLAN[world]
    ends = np.cumsum(dice.integers(80, 121, len(plan)) * LOOK)
    S = int(ends[-1])

    learner = SparseDualBankLearner(way, start, relive, X.shape[1], 10, eps=0.02, delta=0.15, scout_win=20, dtype=X.dtype)
    right = []
    for t in range(S):
        name = names[plan[int(np.searchsorted(ends, t, "right"))]]
        if t % LOOK == 0:
            right.append(100 * float((learner.says(X[:500]) == name[y[:500]]).mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = X[i], name[y[i]]
        learner.step(x1, y1)

    return dict(
        right=np.round(right, 2).tolist(),
        ends=ends.tolist(),
        promotions=learner.promotions,
        fast_triggers=learner.fast_triggers,
        final_k=len(learner.bank),
        grad_steps=learner.total_grad_steps,
        preq_nll=round(learner.nll_sum / max(learner.seen, 1), 5),
        sec=round(time.time() - t0, 2),
    )


def build_together_cifar_v20(world, seed, half=10):
    p = cifar_file(world, "together", seed)
    if p.exists():
        return json.loads(p.read_text()).get("sec", 0.0)
    a = np.load(cifar_probs_file(world, "long", seed))
    b = np.load(cifar_probs_file(world, "recent_best", seed))
    j_l = json.loads(cifar_file(world, "long", seed).read_text())
    j_r = json.loads(cifar_file(world, "recent_best", seed).read_text())
    h0, h1 = a["heard"], b["heard"]
    fade = 0.5 ** (h0.shape[1] / half)
    x = 0.0
    qs = []
    d = (np.log(np.maximum(h1, 0.01)) - np.log(np.maximum(h0, 0.01))).sum(1)
    for v in d:
        qs.append(1.0 / (1.0 + np.exp(-np.clip(x, -50.0, 50.0))))
        x = fade * x + v
    qs = np.array(qs)
    q_ask = qs[::LOOK][:, None, None]
    P_mix = (1.0 - q_ask) * a["asked"] + q_ask * b["asked"]
    right = 100.0 * (P_mix.argmax(2) == a["truth"]).mean(1)
    p1_mix = (1.0 - qs[:, None]) * h0 + qs[:, None] * h1
    preq_nll = float(-np.log(np.maximum(p1_mix, 0.01)).mean())
    res = dict(
        right=np.round(right, 2).tolist(),
        ends=j_l["ends"],
        caught=j_l["caught"],
        final_k=2,
        grad_steps=int(j_l["grad_steps"] + j_r["grad_steps"]),
        preq_nll=round(preq_nll, 5),
        sec=round(j_l["sec"] + j_r["sec"], 2),
    )
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return res["sec"]


def run_cifar_job(job):
    world, way, seed, save_probs, borrow_way = job
    p = cifar_file(world, way, seed)
    if p.exists() and (not save_probs or cifar_probs_file(world, way, seed).exists()):
        return job, round(json.loads(p.read_text()).get("sec", 0), 1)
    if way in ("bank_v20", "scouts_only_v20"):
        res = cifar_v20_life(world, way, seed)
    elif way == "together":
        sec = build_together_cifar_v20(world, seed)
        return job, sec
    else:
        borrowed = None
        if borrow_way is not None:
            borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
        orig_out = B19.OUT_BASE
        B19.OUT_BASE = OUT_BASE
        try:
            res = B19.cifar_v17_with_probs(world, way, seed, borrowed=borrowed, save_probs=save_probs)
        finally:
            B19.OUT_BASE = orig_out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def cifar_parts_from_base(world, way, seed, base):
    j = json.loads(cifar_file(world, way, seed, base=base).read_text())
    r, e, plan = np.array(j["right"]), [0] + [v // LOOK for v in j["ends"]], PLAN[world]
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    f = lambda phases, a, b: np.mean([r[e[p] + a:e[p] + b].mean() for p in phases])
    return np.array([
        r[e[1]:].mean(),
        f(known, 1, 11),
        f(known, 1, 4),
        f(fresh, 1, 11),
        np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in range(1, len(plan))]),
    ])


def insects_v20_job(job):
    stream_name, way, seed, save_probs = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        return f"{stream_name[:6]} {way:16s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom {len(z['promotions'])}  k {int(z['final_k'])}  {float(z['sec']):.1f} s"
    if way == "together":
        build_together_insects_v20(stream_name, seed)
        z = np.load(p)
        return f"{stream_name[:6]} {way:16s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom 0  k 2  {float(z['sec']):.1f} s"

    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    right = np.zeros(len(X), bool)
    probs_out = np.zeros((len(X), 10), np.float16) if save_probs else None
    nll_sum, grad_steps, trig = 0.0, 0, 0

    if way in ("bank_v20", "scouts_only_v20"):
        start, relive, _ = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
        learner = SparseDualBankLearner(way, start, relive, 33, 10, eps=0.02, delta=0.15, scout_win=400, dtype=np.float32, chance_classes=6)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            p_pred = learner.probs(x1)
            right[a:a + NEW] = p_pred.argmax(1) == y1
            learner.step(x1, y1)
        proms = np.array(learner.promotions)
        final_k = len(learner.bank)
        grad_steps = learner.total_grad_steps
        nll_sum = learner.nll_sum
        trig = learner.fast_triggers
    elif way == "recent_twice":
        s1, r1, d1 = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
        s2, r2, d2 = (np.random.default_rng([seed, k, 12]) for k in (11, 12, 18))
        b1 = V17.CleanInsects(s1, r1, d1, 33, len(X) + NEW, "recent")
        b2 = V17.CleanInsects(s2, r2, d2, 33, len(X) + NEW, "recent")
        idx_y = np.arange(NEW)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            p_mix = 0.5 * (B19.net_probs(b1.net, x1) + B19.net_probs(b2.net, x1))
            right[a:a + NEW] = p_mix.argmax(1) == y1
            nll_sum += float(-np.log(np.maximum(p_mix[idx_y, y1], 0.01)).sum())
            b1.learn(x1, y1)
            b2.learn(x1, y1)
            grad_steps += 2
        proms = np.zeros(0, int)
        final_k = 2
    else:
        start, relive, drop = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
        brain = V17.CleanInsects(start, relive, drop, 33, len(X) + NEW, way)
        idx_y = np.arange(NEW)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            p_pred = B19.net_probs(brain.net, x1)
            right[a:a + NEW] = p_pred.argmax(1) == y1
            nll_sum += float(-np.log(np.maximum(p_pred[idx_y, y1], 0.01)).sum())
            if save_probs:
                probs_out[a:a + NEW] = p_pred.astype(np.float16)
            before_steps = len(brain.caught)
            brain.learn(x1, y1)
            grad_steps += 1 + (300 if len(brain.caught) > before_steps and way == "long" else 0)
        proms = np.array(brain.caught)
        final_k = 1

    sec = round(time.time() - t0, 2)
    p.parent.mkdir(parents=True, exist_ok=True)
    save_kw = dict(
        right=right,
        promotions=proms,
        final_k=np.array(final_k),
        grad_steps=np.array(grad_steps),
        fast_triggers=np.array(trig),
        preq_nll=np.array(round(nll_sum / len(X), 5)),
        sec=np.array(sec),
    )
    if save_probs:
        save_kw["probs"] = probs_out
    np.savez_compressed(p, **save_kw)
    return f"{stream_name[:6]} {way:16s} {seed}  from_first {100 * right.mean():5.2f}  whole {100 * right[I.START:].mean():5.2f}  prom {len(proms)}  trig {trig}  k {final_k}  {sec:.1f} s"


def build_together_insects_v20(stream_name, seed, half=10):
    p = insects_file(stream_name, "together", seed)
    if p.exists():
        return
    # Ensure long and recent have probs saved (in INSECTS_OUT if not already)
    for w in ("long", "recent"):
        pw = INSECTS_OUT / stream_name / w / f"{seed}.npz"
        if not pw.exists() or "probs" not in np.load(pw):
            if pw.exists():
                pw.unlink()
            insects_v20_job((stream_name, w, seed, True))
    _, y = I.stream(stream_name, I.READY)
    za = np.load(INSECTS_OUT / stream_name / "long" / f"{seed}.npz")
    zb = np.load(INSECTS_OUT / stream_name / "recent" / f"{seed}.npz")
    pa = za["probs"].astype(np.float32)
    pb = zb["probs"].astype(np.float32)
    n = len(y)
    right = np.zeros(n, bool)
    nll_sum = 0.0
    fade = 0.5 ** (NEW / half)
    x = 0.0
    idx_y = np.arange(NEW)
    for a in range(0, n - NEW + 1, NEW):
        q = 1.0 / (1.0 + np.exp(-np.clip(x, -50.0, 50.0)))
        pmix = (1.0 - q) * pa[a:a + NEW] + q * pb[a:a + NEW]
        y1 = y[a:a + NEW]
        right[a:a + NEW] = pmix.argmax(1) == y1
        nll_sum += float(-np.log(np.maximum(pmix[idx_y, y1], 0.01)).sum())
        ha = np.maximum(pa[a:a + NEW][idx_y, y1], 0.01)
        hb = np.maximum(pb[a:a + NEW][idx_y, y1], 0.01)
        x = fade * x + float((np.log(hb) - np.log(ha)).sum())
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        p,
        right=right,
        promotions=np.zeros(0, int),
        final_k=np.array(2),
        grad_steps=np.array(int(za["grad_steps"]) + int(zb["grad_steps"])),
        preq_nll=np.array(round(nll_sum / n, 5)),
        sec=np.array(round(float(za["sec"]) + float(zb["sec"]), 2)),
    )


def practice_all(workers):
    gate_ok = True
    orig_home = calm.HOME
    out_root = orig_home.parent
    cifar_summary = {}
    for eye_name in ("", "self", "blind"):
        calm.HOME = out_root / ("outside_cifar" if eye_name == "" else f"outside_cifar_{eye_name}")
        V17.ensure_seen(PRACTICE_SEEDS, fixed=900)
        with ProcessPoolExecutor(workers) as ex:
            jobs = [(w, way, s, False, None) for s in PRACTICE_SEEDS for w in WORLDS for way in ("scouts_only_v20", "bank_v20")]
            for j, sec in ex.map(run_cifar_job, jobs):
                print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)

        eye_lbl = "named" if eye_name == "" else eye_name
        for w in WORLDS:
            print(f"\n{eyes_tag()} {w} v20 practice (4 lives):")
            print(f"{'way':16s} {'whole':>7s} {'back':>7s} {'new':>7s} {'b10_30':>7s} {'trig':>6s} {'prom':>6s} {'gs':>7s} {'sec':>6s}")
            rows = {}
            for way, base in (("long", V19_OUT), ("swapfair", V19_OUT), ("recent_best", V19_OUT), ("together", V19_OUT), ("scouts_only_v20", OUT_BASE), ("bank_v20", OUT_BASE)):
                V = np.array([cifar_parts_from_base(w, way, s, base) for s in PRACTICE_SEEDS]).mean(0)
                J = [json.loads(cifar_file(w, way, s, base=base).read_text()) for s in PRACTICE_SEEDS]
                tr = np.mean([j.get("fast_triggers", 0) for j in J])
                pr = np.mean([len(j.get("promotions", j.get("caught", []))) for j in J])
                gs = np.mean([j.get("grad_steps", 0) for j in J])
                sc = np.mean([j.get("sec", 0) for j in J])
                rows[way] = (V, tr, pr, gs, sc)
                print(f"{way:16s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {V[2]:7.2f} {tr:6.1f} {pr:6.1f} {gs:7.0f} {sc:6.1f}")
            cifar_summary[(eye_lbl, w)] = rows
            bv, lv = rows["bank_v20"][0], rows["long"][0]
            if bv[0] < lv[0] - 1.0 or bv[3] < lv[3] - 1.0:
                gate_ok = False

    calm.HOME = orig_home
    for w in WORLDS:
        bv, lv = cifar_summary[("named", w)]["bank_v20"][0], cifar_summary[("named", w)]["long"][0]
        if bv[3] - lv[3] < 2.0:
            gate_ok = False
    if cifar_summary[("named", "many")]["bank_v20"][0][1] - cifar_summary[("named", "many")]["long"][0][1] < 5.0:
        gate_ok = False

    print("\n=== INSECTS PRACTICE (abrupt_balanced, 1190) ===", flush=True)
    ins_res = {}
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.PRACTICE, w, 1190, False) for w in ("long", "recent", "scouts_only_v20", "bank_v20")]
        for line in ex.map(insects_v20_job, jobs):
            print(line, flush=True)
    for w in ("long", "recent", "scouts_only_v20", "bank_v20"):
        z = np.load(insects_file(I.PRACTICE, w, 1190))
        ins_res[w] = (100.0 * float(z["right"][I.START:].mean()), float(z["sec"]))
    speedup = ins_res["long"][1] / max(ins_res["bank_v20"][1], 1e-6)
    if ins_res["bank_v20"][0] <= ins_res["long"][0] or speedup < 5.0:
        gate_ok = False
    print(f"INSECTS abrupt_balanced: bank_v20={ins_res['bank_v20'][0]:.2f} ({ins_res['bank_v20'][1]:.1f}s) vs long={ins_res['long'][0]:.2f} ({ins_res['long'][1]:.1f}s) -> speedup={speedup:.2f}x", flush=True)
    print(f"GATE_PASS: {gate_ok}", flush=True)
    if not gate_ok:
        sys.exit(2)


def cifar_race(workers):
    V17.ensure_seen(RACE_SEEDS, offset=700)
    first = [w for w in CIFAR_RACE_WAYS if w not in ("recent_best", "together")]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(w, way, s, (way == "long"), None) for s in RACE_SEEDS for w in WORLDS for way in first]
        for j, sec in ex.map(run_cifar_job, jobs1):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)
        jobs2 = [(w, "recent_best", s, True, "long") for s in RACE_SEEDS for w in WORLDS]
        for j, sec in ex.map(run_cifar_job, jobs2):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)
        for s in RACE_SEEDS:
            for w in WORLDS:
                build_together_cifar_v20(w, s)
    cifar_show()


def cifar_show():
    ways = CIFAR_RACE_WAYS
    rivals = [w for w in ways if w != "bank_v20"]
    for w in WORLDS:
        V = {way: np.array([cifar_parts_from_base(w, way, s, OUT_BASE) for s in RACE_SEEDS]) for way in ways}
        print(f"\n{eyes_tag()}, {w}, 8 nets (seeds 700-707):")
        print(f"{'':38s}" + "".join(f"{way:>16s}" for way in ways))
        for i, name in enumerate(NAMES):
            print(f"{name:38s}" + "".join(f"{V[way][:, i].mean():16.2f}" for way in ways))
        J_info = {way: [json.loads(cifar_file(w, way, s).read_text()) for s in RACE_SEEDS] for way in ways}
        print(f"{'preq_nll':38s}" + "".join(f"{np.mean([j.get('preq_nll', 0) for j in J_info[way]]):16.4f}" for way in ways))
        print(f"{'grad_steps':38s}" + "".join(f"{np.mean([j.get('grad_steps', 0) for j in J_info[way]]):16.0f}" for way in ways))
        print(f"{'fast_triggers':38s}" + "".join(f"{np.mean([j.get('fast_triggers', 0) for j in J_info[way]]):16.1f}" for way in ways))
        print(f"{'promotions/signs':38s}" + "".join(f"{np.mean([len(j.get('promotions', j.get('caught', []))) for j in J_info[way]]):16.1f}" for way in ways))
        print(f"{'final_k':38s}" + "".join(f"{np.mean([j.get('final_k', 1) for j in J_info[way]]):16.1f}" for way in ways))
        print(f"{'sec/life':38s}" + "".join(f"{np.mean([j.get('sec', 0) for j in J_info[way]]):16.1f}" for way in ways))
        for rv in rivals:
            parts_str = []
            for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                m, lo, hi = V17.ci99(V["bank_v20"][:, idx] - V[rv][:, idx])
                tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")
            print(f"  bank_v20 minus {rv:16s}: " + "  |  ".join(parts_str))


def insects_race(workers):
    ways_to_run = ("recent_twice", "scouts_only_v20", "bank_v20")
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.RACE, w, s, False) for w in ways_to_run for s in INSECTS_RACE_SEEDS]
        for line in ex.map(insects_v20_job, jobs):
            print(line, flush=True)
        # Build together (runs long/recent probs if not already cached in INSECTS_OUT)
        for s in INSECTS_RACE_SEEDS:
            print(insects_v20_job((I.RACE, "together", s, False)), flush=True)
    insects_show()


def insects_show():
    ways = INSECTS_RACE_WAYS
    y = np.unique(np.loadtxt(I.DATA / f"{I.RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(insects_file(I.RACE, w, s))["right"] for s in INSECTS_RACE_SEEDS]) * 100. for w in ways}
    S_sec = {w: round(float(np.mean([float(np.load(insects_file(I.RACE, w, s))["sec"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    P_cnt = {w: round(float(np.mean([len(np.load(insects_file(I.RACE, w, s))["promotions"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    K_cnt = {w: round(float(np.mean([int(np.load(insects_file(I.RACE, w, s))["final_k"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    NLL = {}
    GS = {}
    for w in ways:
        zs = [np.load(insects_file(I.RACE, w, s)) for s in INSECTS_RACE_SEEDS]
        NLL[w] = round(float(np.mean([float(z["preq_nll"]) if "preq_nll" in z else float("nan") for z in zs])), 4)
        GS[w] = int(np.mean([int(z["grad_steps"]) if "grad_steps" in z else -1 for z in zs]))
    print("\nMean sec/life:", S_sec, "| prom:", P_cnt, "| final_k:", K_cnt)
    print("Mean preq_nll:", NLL, "| grad_steps:", GS)
    at = np.arange(n)
    rivals = [w for w in ways if w != "bank_v20"]
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>16s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():16.2f}" for w in ways))
        for b in rivals:
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V["bank_v20"] - V[b]
                nets = D[:, m].mean(1)
                blk = at // I.BLOCK
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                m1, a1, b1 = V17.ci99(nets, 0)
                _, a2, b2 = V17.ci99(blocks, 1)
                word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
            print(f"  bank_v20 - {b:15s}: " + " | ".join(out))


def selftest():
    rng = np.random.default_rng(42)
    x = rng.standard_normal((6, 20))
    y = rng.integers(0, 10, 6)
    w = rng.uniform(0.1, 1.0, 6)
    w /= w.sum()
    ctx = B19.FullNetContext(Net(np.random.default_rng(1), (20, 16, 10)), 20, B19.RingBuffer(20, 20))
    anchor_P = [p + 0.05 * rng.standard_normal(p.shape) for p in ctx.net.P]
    grads = ctx.grads_reg(x, y, w, wd_trunk=2e-3, wd_head=1e-2, anchor_P=anchor_P)

    def loss_fn():
        p = ctx.probs(x)
        ce = float(-np.sum(w * np.log(np.maximum(p[np.arange(len(y)), y], 1e-30))))
        reg_t = 0.5 * 2e-3 * (np.sum((ctx.net.P[0] - anchor_P[0]) ** 2) + np.sum((ctx.net.P[1] - anchor_P[1]) ** 2))
        reg_h = 0.5 * 1e-2 * np.sum(ctx.net.P[2] ** 2)
        return ce + reg_t + reg_h

    max_err = 0.0
    eps = 1e-5
    for arr, grad in zip(ctx.net.P, grads):
        it = np.nditer(arr, flags=["multi_index"], op_flags=["readwrite"])
        while not it.finished:
            idx = it.multi_index
            orig = float(arr[idx])
            arr[idx] = orig + eps
            lp = loss_fn()
            arr[idx] = orig - eps
            lm = loss_fn()
            arr[idx] = orig
            num = (lp - lm) / (2 * eps)
            ana = float(grad[idx])
            err = abs(num - ana) / max(abs(num) + abs(ana), 1e-6)
            if err > max_err:
                max_err = err
            it.iternext()
    print(f"gradcheck_reg: max_rel_err={max_err:.3e}")
    assert max_err < 1e-5
    print("GRADCHECK_REG PASS")

    lrn = SparseDualBankLearner("bank_v20", np.random.default_rng(7), np.random.default_rng(8), 20, 10, eps=0.02, delta=0.15, scout_win=20)
    for _ in range(130):
        lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
    c1 = lrn.bank[0].clone(fresh_adam=False, buf=B19.make_ctx_buffer("res1000", 20, np.float32, lrn.buf_rng))
    lrn.bank.append(c1)
    lrn.occ = np.append(lrn.occ, 1.0)
    lrn.age.append(0)
    lrn.pi_route = np.array([0.05, 0.90, 0.05])
    snap_P = [p.copy() for p in lrn.bank[0].net.P]
    snap_M = [m.copy() for m in lrn.bank[0].net.M]
    snap_t = lrn.bank[0].net.t
    lrn._trigger_fast_scout(lrn.bank[1])
    t0_trig = lrn.last_fast_trigger_t
    for _ in range(4):
        lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
        assert not lrn._fast_ready()
    print("WARMUP_GATE PASS")
    for p0, p1 in zip(snap_P, lrn.bank[0].net.P):
        assert np.array_equal(p0, p1)
    for m0, m1 in zip(snap_M, lrn.bank[0].net.M):
        assert np.array_equal(m0, m1)
    assert snap_t == lrn.bank[0].net.t
    print("FREEZE_CHECK PASS")

    # Cooldown check: trigger count cannot increase within 80 steps of t0_trig
    trig_before = lrn.fast_triggers
    for _ in range(50):
        lrn.bank_ll_slow = 0.0
        lrn.bank_ll_fast = -5.0
        lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
    assert lrn.fast_triggers == trig_before, f"cooldown violated: {lrn.fast_triggers} != {trig_before}"
    print("COOLDOWN_CHECK PASS")

    so = SparseDualBankLearner("scouts_only_v20", np.random.default_rng(3), np.random.default_rng(4), 20, 10, eps=0.02, delta=0.15, scout_win=20)
    for _ in range(150):
        xb = rng.standard_normal((2, 20)).astype(np.float32)
        yb = rng.integers(0, 10, 2)
        _ = so.probs(xb)
        so.step(xb, yb)
    assert len(so.bank) == 0 and so.seen == 300
    print("SCOUTS_ONLY PASS")
    print("SELFTEST ALL PASS")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "practice_all":
        practice_all(int(sys.argv[2]))
    elif cmd == "race":
        cifar_race(int(sys.argv[2]))
    elif cmd == "show":
        cifar_show()
    elif cmd == "insects_race":
        insects_race(int(sys.argv[2]))
    elif cmd == "insects_show":
        insects_show()
