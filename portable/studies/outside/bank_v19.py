"""Dual-Speed Bayesian Context Bank + Reservoir Memory & Smooth-Drift Mixing (design/memory_outside_v19.md).
  python bank_v19.py selftest
  python bank_v19.py bitcheck
  EYES= | self | blind python bank_v19.py practice 4
  python bank_v19.py insects_practice 4
  EYES= | self | blind python bank_v19.py race 4 <winner_way> <ways_csv>
  EYES= | self | blind python bank_v19.py show <winner_way> <ways_csv>
  python bank_v19.py insects_race 4 <winner_way> <ways_csv>
  python bank_v19.py insects_show <winner_way> <ways_csv>
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from copy import deepcopy  # noqa: E402
from pathlib import Path  # noqa: E402

try:
    import sklearn.datasets  # noqa: F401
except ImportError:
    sys.modules["sklearn"] = types.ModuleType("sklearn")
    _ds = types.ModuleType("sklearn.datasets")
    _ds.load_digits = lambda: None
    sys.modules["sklearn.datasets"] = _ds

import calm  # noqa: E402
import clean_v17 as V17  # noqa: E402
import insects as I  # noqa: E402
import numpy as np  # noqa: E402
import rivals as R  # noqa: E402
from ask import Net, usual  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v19"
INSECTS_OUT = Path(__file__).resolve().parents[2] / "output" / "outside_v19_insects"
WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, OLD, LAST, LOOK, DAY, HEAR, EVERY, EXTRA, AGAINST = (
    R.NEW, R.OLD, R.LAST, R.LOOK, R.DAY, R.HEAR, R.EVERY, 300, R.AGAINST,
)
PRACTICE_SEEDS = range(920, 924)
RACE_SEEDS = range(700, 708)
INSECTS_RACE_SEEDS = range(1500, 1508)
NAMES = V17.NAMES

ARCH_SPECS = {
    "bank_v18": dict(buf_mode="fifo200", use_guards=False, use_fast_scout=False, pred_half=None, k_max=7),
    "bank_res": dict(buf_mode="res1000", use_guards=True, use_fast_scout=False, pred_half=None, k_max=7),
    "bank_hyb": dict(buf_mode="hyb1000", use_guards=True, use_fast_scout=False, pred_half=None, k_max=7),
    "bank_dual": dict(buf_mode="res1000", use_guards=True, use_fast_scout=True, pred_half=None, k_max=7),
    "bank_full": dict(buf_mode="res1000", use_guards=True, use_fast_scout=True, pred_half=10, k_max=7),
    "bank_full20": dict(buf_mode="res1000", use_guards=True, use_fast_scout=True, pred_half=20, k_max=7),
    "bank_full_hyb": dict(buf_mode="hyb1000", use_guards=True, use_fast_scout=True, pred_half=10, k_max=7),
    "scouts_only": dict(buf_mode="res1000", use_guards=False, use_fast_scout=True, pred_half=10, k_max=0),
}


def eyes_tag():
    return calm.HOME.name


def cifar_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}.json"


def cifar_probs_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}_probs.npz"


def insects_file(stream_name, way, seed):
    return INSECTS_OUT / stream_name / way / f"{seed}.npz"


class RingBuffer:
    def __init__(self, cap, wide, dtype=np.float32):
        self.cap = cap
        self.x = np.zeros((cap, wide), dtype)
        self.y = np.zeros(cap, int)
        self.n = 0
        self.pos = 0

    def add_batch(self, x1, y1):
        for k in range(len(y1)):
            self.x[self.pos] = x1[k]
            self.y[self.pos] = y1[k]
            self.pos = (self.pos + 1) % self.cap
            if self.n < self.cap:
                self.n += 1

    def sample(self, rng, m):
        idx = rng.integers(0, self.n, m)
        return self.x[idx], self.y[idx]

    def copy_from(self, other):
        self.n = min(other.n, self.cap)
        if other.n <= self.cap:
            self.x[:self.n] = other.x[:self.n]
            self.y[:self.n] = other.y[:self.n]
            self.pos = other.pos % self.cap
        else:
            start = (other.pos - self.cap) % other.cap
            idx = (np.arange(self.cap) + start) % other.cap
            self.x[:] = other.x[idx]
            self.y[:] = other.y[idx]
            self.pos = 0


class ReservoirBuffer:
    def __init__(self, cap, wide, dtype=np.float32, rng=None):
        self.cap = cap
        self.x = np.zeros((cap, wide), dtype)
        self.y = np.zeros(cap, int)
        self.n = 0
        self.seen = 0
        self.rng = rng if rng is not None else np.random.default_rng(0)

    def add_batch(self, x1, y1):
        for k in range(len(y1)):
            self.seen += 1
            if self.n < self.cap:
                self.x[self.n] = x1[k]
                self.y[self.n] = y1[k]
                self.n += 1
            else:
                r = int(self.rng.integers(0, self.seen))
                if r < self.cap:
                    self.x[r] = x1[k]
                    self.y[r] = y1[k]

    def sample(self, rng, m):
        idx = rng.integers(0, self.n, m)
        return self.x[idx], self.y[idx]

    def seed_from_ring(self, ring):
        m = min(ring.n, self.cap)
        if m > 0:
            self.x[:m] = ring.x[:m]
            self.y[:m] = ring.y[:m]
        self.n = m
        self.seen = m


class HybridBuffer:
    """500 recent FIFO + 500 uniform reservoir over displaced older moments."""
    def __init__(self, recent_cap, res_cap, wide, dtype=np.float32, rng=None):
        self.recent = RingBuffer(recent_cap, wide, dtype)
        self.res = ReservoirBuffer(res_cap, wide, dtype, rng=rng)
        self.cap = recent_cap + res_cap

    @property
    def n(self):
        return self.recent.n + self.res.n

    def add_batch(self, x1, y1):
        for k in range(len(y1)):
            if self.recent.n == self.recent.cap:
                ox = self.recent.x[self.recent.pos:self.recent.pos + 1]
                oy = self.recent.y[self.recent.pos:self.recent.pos + 1]
                self.res.add_batch(ox, oy)
            self.recent.add_batch(x1[k:k + 1], y1[k:k + 1])

    def sample(self, rng, m):
        tot = self.n
        idx = rng.integers(0, tot, m)
        rn = self.recent.n
        m_rec = idx < rn
        bx = np.empty((m, self.recent.x.shape[1]), self.recent.x.dtype)
        by = np.empty(m, int)
        if m_rec.any():
            ir = idx[m_rec]
            bx[m_rec], by[m_rec] = self.recent.x[ir], self.recent.y[ir]
        if (~m_rec).any():
            iq = idx[~m_rec] - rn
            bx[~m_rec], by[~m_rec] = self.res.x[iq], self.res.y[iq]
        return bx, by

    def seed_from_ring(self, ring):
        m = min(ring.n, self.recent.cap)
        if ring.n <= self.recent.cap:
            self.recent.copy_from(ring)
            self.res.n = 0
            self.res.seen = 0
        else:
            # Put oldest into res, newest recent_cap into recent
            idx = (np.arange(ring.n) + (ring.pos if ring.n == ring.cap else 0)) % ring.cap
            split = ring.n - self.recent.cap
            self.res.add_batch(ring.x[idx[:split]], ring.y[idx[:split]])
            self.recent.add_batch(ring.x[idx[split:]], ring.y[idx[split:]])


def make_ctx_buffer(buf_mode, wide, dtype, rng):
    if buf_mode == "fifo200":
        return RingBuffer(200, wide, dtype)
    if buf_mode == "res1000":
        return ReservoirBuffer(1000, wide, dtype, rng=rng)
    if buf_mode == "hyb1000":
        return HybridBuffer(500, 500, wide, dtype, rng=rng)
    raise ValueError(buf_mode)


class FullNetContext:
    def __init__(self, net, wide, buf, dtype=np.float32):
        self.net = net
        self.wide = wide
        self.dtype = dtype
        self.buf = buf
        self.grad_steps = 0

    def probs(self, x):
        W, b, U, c = self.net.P
        h = np.maximum(x @ W + b, 0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def learn(self, x, y, w):
        self.net.learn(x, y, w)
        self.grad_steps += 1

    def grads_reg(self, x, y, w, wd_trunk=0.0, wd_head=0.0, anchor_P=None):
        W, b, U, c = self.net.P
        h = np.maximum(x @ W + b, 0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1
        p *= w[:, None]
        g_U = h.T @ p
        if wd_head:
            g_U = g_U + wd_head * U
        g_c = p.sum(0)
        dh = (p @ U.T) * (h > 0)
        g_W = x.T @ dh
        g_b = dh.sum(0)
        if wd_trunk and anchor_P is not None:
            g_W = g_W + wd_trunk * (W - anchor_P[0])
            g_b = g_b + wd_trunk * (b - anchor_P[1])
        return (g_W, g_b, g_U, g_c)

    def learn_reg(self, x, y, w, lr_trunk=1e-3, lr_head=4e-3, wd_trunk=0.0, wd_head=0.0, anchor_P=None):
        grads = self.grads_reg(x, y, w, wd_trunk=wd_trunk, wd_head=wd_head, anchor_P=anchor_P)
        self.net.t += 1
        t = self.net.t
        lrs = (lr_trunk, lr_trunk, lr_head, lr_head)
        b1 = 1.0 - 0.9 ** t
        b2 = 1.0 - 0.999 ** t
        for i, g in enumerate(grads):
            self.net.M[i] += 0.1 * (g - self.net.M[i])
            self.net.V[i] += 0.001 * (g * g - self.net.V[i])
            self.net.P[i] -= lrs[i] * (self.net.M[i] / b1) / (np.sqrt(self.net.V[i] / b2) + 1e-8)
        self.grad_steps += 1

    def clone(self, fresh_adam=True, buf=None):
        new_net = deepcopy(self.net)
        if fresh_adam:
            new_net.M = [np.zeros_like(p) for p in new_net.P]
            new_net.V = [np.zeros_like(p) for p in new_net.P]
            new_net.t = 0
        if buf is None:
            buf = RingBuffer(20, self.wide, self.dtype)
        return FullNetContext(new_net, self.wide, buf, self.dtype)


class DualBankLearner:
    """Sticky-HMM Bayesian Context Bank + Dual-Speed Scouts."""
    CTX_CAP = 1000
    DELAY = 10
    SURPRISE_THR = 0.45
    WARMUP_STEPS = 5

    def __init__(
        self,
        way,
        start_rng,
        relive_rng,
        d_in,
        n_classes,
        eps=0.02,
        delta=0.15,
        scout_win=20,
        dtype=np.float32,
        chance_classes=None,
    ):
        spec = ARCH_SPECS[way]
        self.way = way
        self.buf_mode = spec["buf_mode"]
        self.use_guards = spec["use_guards"]
        self.use_fast_scout = spec["use_fast_scout"]
        self.pred_half = spec["pred_half"]
        self.k_max = spec["k_max"]
        self.relive = relive_rng
        self.buf_rng = np.random.default_rng(int(relive_rng.integers(0, 2**31 - 1)))
        self.d_in = d_in
        self.n_classes = n_classes
        self.chance_classes = chance_classes or n_classes
        self.eps = eps
        self.delta = delta
        self.scout_win = scout_win
        self.dtype = dtype

        self.win_steps = max(50, scout_win // (2 * NEW)) if self.use_guards else 50
        self.n_consec = 2
        self.min_occ_age = 500
        self.prom_cooldown = max(150, 2 * scout_win // NEW) if self.use_guards else 0

        base_net = Net(start_rng, (d_in, 128, n_classes))
        if self.k_max == 0:
            self.bank = []
            self.steady_scout = FullNetContext(base_net, d_in, RingBuffer(scout_win, d_in, dtype), dtype)
        else:
            c0 = FullNetContext(base_net, d_in, make_ctx_buffer(self.buf_mode, d_in, dtype, self.buf_rng), dtype)
            self.bank = [c0]
            self.steady_scout = None

        self.fast_scout = None
        self.fast_anchor_P = None
        self.fast_active = False
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None

        self.pi_route = np.array([1.0], dtype=float)
        self.log_w = np.array([0.0], dtype=float)
        self.occ = np.array([1.0], dtype=float) if self.k_max > 0 else np.zeros(0, float)
        self.age = [0] if self.k_max > 0 else []
        self.seen = 0
        self.t = 0
        self.last_prom_t = -10**9
        self.last_200 = RingBuffer(200, d_in, dtype)
        self.recent_clean = RingBuffer(8, d_in, dtype)
        self.stage = deque()

        self.ema_adv = 0.0
        self.reanchor_streak = 0
        self.bank_ll_slow = None
        self.bank_ll_fast = None

        self.win_steady_advs = []
        self.win_fast_advs = []
        self.win_steady_lls = []
        self.win_fast_lls = []
        self.win_streak = 0
        self.promotions = []
        self.fast_triggers = 0
        self.total_grad_steps = 0
        self.nll_sum = 0.0

    def _fast_ready(self):
        return self.fast_active and self.fast_steps >= self.WARMUP_STEPS

    def _active_models(self):
        models = list(self.bank)
        if self.steady_scout is not None:
            models.append(self.steady_scout)
        if self._fast_ready():
            models.append(self.fast_scout)
        return models

    def _pred_weights(self):
        if self.pred_half is None:
            return self.pi_route
        lw = self.log_w - self.log_w.max()
        p = np.exp(lw)
        return p / p.sum()

    def probs(self, x):
        models = self._active_models()
        w = self._pred_weights()
        out = np.zeros((len(x), self.n_classes), dtype=float)
        for k, m in enumerate(models):
            out += w[k] * m.probs(x)
        return out

    def says(self, x):
        return self.probs(x).argmax(1)

    def _train_ctx(self, ctx, x1, y1, min_buf):
        if ctx.buf.n >= min_buf:
            bx, by = ctx.buf.sample(self.relive, OLD)
            x = np.vstack([x1, bx])
            y = np.append(y1, by)
            w = np.append(np.full(len(y1), 0.5 / len(y1)), np.full(OLD, 0.5 / OLD))
        else:
            x, y, w = x1, y1, np.full(len(y1), 1.0 / len(y1))
        ctx.learn(x, y, w)
        self.total_grad_steps += 1

    def _train_fast_scout(self, x1, y1):
        m_steps = 8 if self.fast_steps <= 30 else (2 if self.fast_steps <= 80 else 1)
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
        fast_buf = RingBuffer(200, self.d_in, self.dtype)
        fast_buf.copy_from(self.recent_clean)
        self.fast_scout = source_ctx.clone(fresh_adam=True, buf=fast_buf)
        self.fast_anchor_P = [p.copy() for p in self.fast_scout.net.P]
        self.fast_active = True
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None
        self.fast_triggers += 1

    def _deactivate_fast_scout(self):
        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
            self.pi_route /= max(self.pi_route.sum(), 1e-12)
            self.log_w = self.log_w[:-1].copy()
        self.fast_active = False
        self.fast_scout = None
        self.fast_anchor_P = None
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None

    def step(self, x1, y1):
        """Strictly causal: score BEFORE updating, then update and route."""
        idx_y = np.arange(len(y1))
        P_mix = self.probs(x1)
        self.nll_sum += float(-np.log(np.maximum(P_mix[idx_y, y1], 0.01)).sum())

        self.last_200.add_batch(x1, y1)
        self.recent_clean.add_batch(x1, y1)

        # scouts_only control (k_max == 0)
        if self.k_max == 0:
            models = self._active_models()
            P_list = [m.probs(x1) for m in models]
            ll = np.array([np.log(np.maximum(Pk[idx_y, y1], 0.01)).sum() for Pk in P_list], dtype=float)
            cur_steady_ll = float(ll[0] / len(y1))

            if self.pred_half is not None:
                fade = 0.5 ** (len(y1) / self.pred_half)
                self.log_w = fade * self.log_w + ll
                self.log_w -= self.log_w.max()

            if self.steady_ll_slow is None if hasattr(self, "steady_ll_slow") else True:
                self.steady_ll_slow = cur_steady_ll
                self.steady_ll_fast = cur_steady_ll
            else:
                w_pred = self._pred_weights()
                if (not self._fast_ready()) or w_pred[0] >= 0.50:
                    self.steady_ll_slow = 0.99 * self.steady_ll_slow + 0.01 * cur_steady_ll
                self.steady_ll_fast = 0.75 * self.steady_ll_fast + 0.25 * cur_steady_ll

            self.steady_scout.buf.add_batch(x1, y1)
            self._train_ctx(self.steady_scout, x1, y1, min_buf=2)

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
                        self.fast_ll_fast = 0.75 * self.fast_ll_fast + 0.25 * cur_f_ll

                w_pred = self._pred_weights()
                if self._fast_ready() and w_pred[0] > 0.90:
                    self.fast_calm_streak += 1
                else:
                    self.fast_calm_streak = 0

                if self.fast_calm_streak >= 30:
                    self._deactivate_fast_scout()
                elif self.fast_steps >= 40 and self.fast_ll_slow is not None and (self.fast_ll_slow - self.fast_ll_fast >= self.SURPRISE_THR):
                    self._deactivate_fast_scout()
                    self._trigger_fast_scout(self.steady_scout)
            elif self.seen >= 200 and (self.steady_ll_slow - self.steady_ll_fast >= self.SURPRISE_THR):
                self._trigger_fast_scout(self.steady_scout)

            self.seen += len(y1)
            self.t += 1
            return

        # Warmup phase before first scout spawn (seen < 200)
        if self.steady_scout is None:
            self.bank[0].buf.add_batch(x1, y1)
            self._train_ctx(self.bank[0], x1, y1, min_buf=32)
            self.age[0] += 1
            self.seen += len(y1)
            self.t += 1
            if self.seen >= 200:
                self.steady_scout = self.bank[0].clone(fresh_adam=True, buf=RingBuffer(self.scout_win, self.d_in, self.dtype))
                self.pi_route = np.array([1.0 - self.eps, self.eps], dtype=float)
                self.log_w = np.log(np.maximum(self.pi_route, 1e-12))
            return

        K = len(self.bank)
        fast_ready = self._fast_ready()
        models = self._active_models()
        P_list = [m.probs(x1) for m in models]
        ll = np.array([np.log(np.maximum(Pk[idx_y, y1], 0.01)).sum() for Pk in P_list], dtype=float)

        # Bank-only mixture & best single bank context LL for promotion guard
        pi_bank = self.pi_route[:K]
        pi_bank_norm = pi_bank / max(pi_bank.sum(), 1e-12)
        P_bank_mix = np.zeros_like(P_list[0])
        for k in range(K):
            P_bank_mix += pi_bank_norm[k] * P_list[k]
        ll_bank_mix = float(np.log(np.maximum(P_bank_mix[idx_y, y1], 0.01)).sum())
        ll_bank_best = float(np.max(ll[:K]))
        ll_steady = float(ll[K])
        ll_fast = float(ll[-1]) if fast_ready else -1e9

        # Sticky-HMM route posterior
        prior = (1.0 - self.eps) * self.pi_route + self.eps / len(self.pi_route)
        log_post = np.log(np.maximum(prior, 1e-12)) + ll
        log_post -= log_post.max()
        self.pi_route = np.exp(log_post)
        self.pi_route /= self.pi_route.sum()

        # Discounted prequential prediction weights
        if self.pred_half is not None:
            fade = 0.5 ** (len(y1) / self.pred_half)
            self.log_w = fade * self.log_w + ll
            self.log_w -= self.log_w.max()

        self.occ = 0.9995 * self.occ + self.pi_route[:K]
        for k in range(K):
            self.age[k] += 1

        k_star = int(np.argmax(self.pi_route[:K]))
        if self.pi_route[k_star] >= 0.50:
            self._train_ctx(self.bank[k_star], x1, y1, min_buf=32)

        # 10-step delayed staging queue for stored context buffers
        self.stage.append((self.t, x1, y1, k_star))
        if self.stage[0][0] <= self.t - self.DELAY:
            _, x_old, y_old, k_old = self.stage.popleft()
            if k_old < K and k_star == k_old and self.pi_route[k_star] >= 0.80:
                self.bank[k_old].buf.add_batch(x_old, y_old)

        # Steady scout always adapts
        self.steady_scout.buf.add_batch(x1, y1)
        self._train_ctx(self.steady_scout, x1, y1, min_buf=2)

        # Bank LL EMAs for surprise trigger
        cur_bank_ll = ll_bank_mix / len(y1)
        if self.bank_ll_slow is None:
            self.bank_ll_slow = cur_bank_ll
            self.bank_ll_fast = cur_bank_ll
        else:
            if self.pi_route[k_star] >= 0.50:
                self.bank_ll_slow = 0.99 * self.bank_ll_slow + 0.01 * cur_bank_ll
            self.bank_ll_fast = 0.75 * self.bank_ll_fast + 0.25 * cur_bank_ll

        # Fast scout update / warmup / deactivation / re-trigger
        if self.use_fast_scout:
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
                        self.fast_ll_fast = 0.75 * self.fast_ll_fast + 0.25 * cur_f_ll

                if self.pi_route[k_star] > 0.90:
                    self.fast_calm_streak += 1
                else:
                    self.fast_calm_streak = 0

                if self.fast_calm_streak >= 30:
                    self._deactivate_fast_scout()
                elif self.fast_steps >= 40 and self.fast_ll_slow is not None and (self.fast_ll_slow - self.fast_ll_fast >= self.SURPRISE_THR):
                    self._deactivate_fast_scout()
                    self._trigger_fast_scout(self.bank[k_star])
            else:
                if (self.bank_ll_slow - self.bank_ll_fast >= self.SURPRISE_THR) or (self.pi_route[K] >= 0.50):
                    self._trigger_fast_scout(self.bank[k_star])

        # Steady scout re-anchor logic
        adv_steady = (ll_steady - ll_bank_mix) / len(y1)
        self.ema_adv = 0.95 * self.ema_adv + 0.05 * adv_steady
        if self.pi_route[k_star] > 0.90 and self.ema_adv < 0.0:
            self.reanchor_streak += 1
        else:
            self.reanchor_streak = 0

        if self.reanchor_streak >= 50:
            old_buf = self.steady_scout.buf
            self.steady_scout = self.bank[k_star].clone(fresh_adam=(not self.use_guards), buf=old_buf)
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

        # Promotion window evaluation (beat bank mix AND best individual bank context when guards enabled)
        ref_ll = max(ll_bank_mix, ll_bank_best) if self.use_guards else ll_bank_mix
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
            cooldown_ok = (self.t - self.last_prom_t) >= self.prom_cooldown
            if cooldown_ok and best_adv >= self.delta and best_ll > chance_floor:
                self.win_streak += 1
            else:
                self.win_streak = 0

            if self.win_streak >= self.n_consec:
                self.win_streak = 0
                use_fast_winner = (m_f_adv > m_s_adv) and self._fast_ready()
                self._promote(k_star, use_fast_winner)

        self.seen += len(y1)
        self.t += 1

    def _promote(self, k_star, use_fast_winner):
        K = len(self.bank)
        evict_idx = None
        if K >= self.k_max:
            eligible = [k for k in range(K) if self.age[k] >= self.min_occ_age]
            if not eligible:
                return
            evict_idx = min(eligible, key=lambda k: self.occ[k])

        src = self.fast_scout if use_fast_winner else self.steady_scout
        new_buf = make_ctx_buffer(self.buf_mode, self.d_in, self.dtype, self.buf_rng)
        seed_ring = self.fast_scout.buf if use_fast_winner else self.last_200
        if hasattr(new_buf, "seed_from_ring"):
            new_buf.seed_from_ring(seed_ring)
        else:
            new_buf.copy_from(seed_ring)

        new_ctx = src.clone(fresh_adam=False, buf=new_buf)
        scout_mass = float(max(self.pi_route[K], self.pi_route[-1] if self._fast_ready() else 0.0))

        # Remove fast scout from routing/pred vectors before inserting context
        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
            self.log_w = self.log_w[:-1].copy()
        self.fast_active = False
        self.fast_scout = None
        self.fast_anchor_P = None
        self.fast_steps = 0
        self.fast_calm_streak = 0

        if evict_idx is not None:
            self.bank[evict_idx] = new_ctx
            self.occ[evict_idx] = 1.0
            self.age[evict_idx] = 0
            self.pi_route[evict_idx] = max(scout_mass, 0.50)
            self.pi_route[K] = self.eps
            self.pi_route /= self.pi_route.sum()
            self.log_w[evict_idx] = self.log_w.max()
            self.log_w[K] = self.log_w.max() + np.log(self.eps)
        else:
            self.bank.append(new_ctx)
            self.occ = np.append(self.occ, 1.0)
            self.age.append(0)
            new_pi = np.zeros(len(self.bank) + 1, dtype=float)
            new_pi[:K] = self.pi_route[:K]
            new_pi[K] = max(scout_mass, 0.50)
            new_pi[-1] = self.eps
            new_pi /= new_pi.sum()
            self.pi_route = new_pi
            new_lw = np.zeros(len(self.bank) + 1, dtype=float)
            new_lw[:K] = self.log_w[:K]
            new_lw[K] = self.log_w.max()
            new_lw[-1] = self.log_w.max() + np.log(self.eps)
            self.log_w = new_lw

        old_buf = self.steady_scout.buf
        self.steady_scout = new_ctx.clone(fresh_adam=(not self.use_guards), buf=old_buf)
        self.reanchor_streak = 0
        self.last_prom_t = self.t
        self.promotions.append(self.t)


def net_probs(net, x):
    h = np.maximum(x @ net.P[0] + net.P[1], 0)
    s = h @ net.P[2] + net.P[3]
    s = s - s.max(1, keepdims=True)
    p = np.exp(s)
    return p / p.sum(1, keepdims=True)


def cifar_v17_with_probs(world, way, seed, borrowed=None, save_probs=False):
    """Exact copy of V17.cifar_life loop for long/recent_best/swapfair, also tracking preq_nll, grad_steps, and optional probs."""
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
    net = Net(start, (X.shape[1], 128, 10))

    cap = S * NEW
    mx, my, md = np.zeros((cap, X.shape[1]), X.dtype), np.zeros(cap, int), np.zeros(cap, int)
    lx, ly = np.zeros((LAST, X.shape[1]), X.dtype), np.zeros(LAST, int)
    is_recent = way.startswith("recent")
    recent_len = 10 if (is_recent and eyes_tag().endswith("_blind")) else 20
    is_swap = way.startswith("swapfair")

    n, seen, right, near = 0, 0, [], None
    fits, before = np.ones(0, bool), None
    caught, inner = [], []
    shelf, me, shots, used, reloads = {}, 0, [], [0], 0
    borrowed_set = set(borrowed) if borrowed is not None else set()
    grad_steps, nll_sum = 0, 0.0
    heard, asked, truth = ([] if save_probs else None), ([] if save_probs else None), ([] if save_probs else None)

    def old_moments(m):
        if is_recent:
            return relive.integers(n - recent_len, n, m)
        verdict = np.append(fits, np.ones(max(0, seen // DAY + 1 - len(fits)), bool))
        may = np.flatnonzero(verdict[md[:n]])
        if len(may) == 0:
            return relive.integers(max(0, n - 20), n, m)
        return relive.choice(may, m)

    for t in range(S):
        name = names[plan[int(np.searchsorted(ends, t, "right"))]]
        if t % LOOK == 0:
            p_ask = net_probs(net, X[:500])
            right.append(100 * float((p_ask.argmax(1) == name[y[:500]]).mean()))
            if save_probs:
                asked.append(p_ask.astype(np.float32))
                truth.append(name[y[:500]].astype(np.int8))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = X[i], name[y[i]]
        p1 = net_probs(net, x1)[np.arange(len(y1)), y1]
        nll_sum += float(-np.log(np.maximum(p1, 0.01)).sum())
        if save_probs:
            heard.append(p1.astype(np.float32))

        x, a, w, extra = x1, y1, np.full(NEW, 1 / NEW), False
        if t % 50 == 0 and is_swap:
            shots = (shots + [(t, deepcopy(net))])[-3:]

        if seen >= LAST:
            if near is None or t % 20 == 0:
                near = usual(net.sees(lx))
            if not is_recent and t % EVERY == 0:
                D, Q, A = seen // DAY, lx[-HEAR:], ly[-HEAR:]
                here = int(np.searchsorted(md[:n], D))
                if here > 0:
                    M, day = mx[:here], md[:here]
                    Q_s, M_s = net.sees(Q), net.sees(M)
                    dist = (Q_s ** 2).sum(1)[:, None] - 2 * Q_s @ M_s.T + (M_s ** 2).sum(1)
                    have, first = np.unique(day, return_index=True)
                    low = np.minimum.reduceat(dist, first, 1)
                    hit = dist == np.repeat(low, np.diff(np.append(first, here)), 1)
                    nearest = np.minimum.reduceat(np.where(hit, np.arange(here), here), first, 1)
                    other = my[nearest] != A[:, None]
                    close = low <= near
                    cnt, bad = np.zeros(D, int), np.zeros(D, int)
                    cnt[have], bad[have] = close.sum(0), (close & other).sum(0)
                    usually = float(np.median(inner[-10:])) if inner else 0.
                    bar = usually + AGAINST * (1 - usually)
                    fits = (cnt < 4) | (bad <= bar * cnt)
                    fits[-1] |= (D * DAY > seen - HEAR)
                    if before is None:
                        before = fits.copy()
                    old = have[have < len(before) - 1]
                    changed = (fits[old] != before[old]).mean() > .5 if len(old) else False
                    if len(old) >= 5 and changed:
                        before = fits.copy()
                        caught.append(t)
                        extra = (way != "swapfair")
                        if is_swap:
                            cur_score = float((net.says(lx[-HEAR:]) == A).mean())
                            score = {k: float((v.says(lx[-HEAR:]) == A).mean()) for k, v in shelf.items() if k != me}
                            shelf[me] = [v for s, v in shots if s <= t - 50][-1]
                            best = max(score, key=score.get) if score else None
                            if best is not None and score[best] >= cur_score:
                                me, net = best, deepcopy(shelf[best])
                                reloads += 1
                            else:
                                me = max(used) + 1
                            used.append(me)
                            shots = [(t - 50, deepcopy(net))]
                    elif len(fits) > len(before):
                        before = np.append(before, fits[len(before):])

            if extra or t in borrowed_set:
                for _ in range(EXTRA):
                    bx, by = mx[old_moments(OLD)], my[old_moments(OLD)] if False else (None, None)
                    idx_m = old_moments(OLD)
                    net.learn(mx[idx_m], my[idx_m], np.full(OLD, 1 / OLD))
                    grad_steps += 1
            idx_m = old_moments(OLD)
            bx, by = mx[idx_m], my[idx_m]
            x, a, w = np.vstack([x1, bx]), np.append(y1, by), np.append(np.full(NEW, .5 / NEW), np.full(OLD, .5 / OLD))

        net.learn(x, a, w)
        grad_steps += 1
        mx[n:n + NEW], my[n:n + NEW], md[n:n + NEW] = x1, y1, seen // DAY
        n += NEW
        lx, ly = np.vstack([lx[NEW:], x1]), np.append(ly[NEW:], y1)
        seen += NEW
        if seen % DAY == 0:
            P = net.sees(lx[-DAY:])
            q = (P ** 2).sum(1)
            inner.append(float((ly[-DAY:][(q[:, None] - 2 * P @ P.T + q + 1e9 * np.eye(DAY)).argmin(1)] != ly[-DAY:]).mean()))

    res = dict(
        right=np.round(right, 2).tolist(),
        ends=ends.tolist(),
        caught=caught,
        reloads=reloads,
        final_k=len(shelf) + 1 if is_swap else 1,
        grad_steps=grad_steps,
        preq_nll=round(nll_sum / max(seen, 1), 5),
        sec=round(time.time() - t0, 2),
    )
    if save_probs:
        pf = cifar_probs_file(world, way, seed)
        pf.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(pf, heard=np.array(heard), asked=np.array(asked), truth=np.array(truth))
    return res


def build_together_cifar(world, seed, half=10):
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


def cifar_v19_life(world, way, seed, eps=0.02, delta=0.15, scout_win=20):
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

    learner = DualBankLearner(way, start, relive, X.shape[1], 10, eps=eps, delta=delta, scout_win=scout_win, dtype=X.dtype)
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


def run_cifar_job(job):
    world, way, seed, save_probs, borrow_way = job
    p = cifar_file(world, way, seed)
    if p.exists() and (not save_probs or cifar_probs_file(world, way, seed).exists()):
        return job, round(json.loads(p.read_text()).get("sec", 0), 1)
    if way in ARCH_SPECS:
        res = cifar_v19_life(world, way, seed)
    elif way == "together":
        sec = build_together_cifar(world, seed)
        return job, sec
    else:
        borrowed = None
        if borrow_way is not None:
            borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
        res = cifar_v17_with_probs(world, way, seed, borrowed=borrowed, save_probs=save_probs)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def cifar_parts(world, way, seed):
    j = json.loads(cifar_file(world, way, seed).read_text())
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


def cifar_practice(workers):
    V17.ensure_seen(PRACTICE_SEEDS, fixed=900)
    base_ways = ["long", "swapfair", "scouts_only"] + [w for w in ARCH_SPECS if w != "scouts_only"]
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(w, way, s, (way == "long"), None) for s in PRACTICE_SEEDS for w in WORLDS for way in base_ways]
        for j, sec in ex.map(run_cifar_job, jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[2]}  {sec:.1f} s", flush=True)
        rec_jobs = [(w, "recent_best", s, True, "long") for s in PRACTICE_SEEDS for w in WORLDS]
        for j, sec in ex.map(run_cifar_job, rec_jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[2]}  {sec:.1f} s", flush=True)
        for s in PRACTICE_SEEDS:
            for w in WORLDS:
                build_together_cifar(w, s)

    ways = ["long", "swapfair", "recent_best", "together", "scouts_only"] + [w for w in ARCH_SPECS if w != "scouts_only"]
    for w in WORLDS:
        print(f"\n{eyes_tag()} {w} v19 practice (4 lives):")
        print(f"{'way':14s} {'whole':>7s} {'back':>7s} {'new':>7s} {'b10_30':>7s} {'nll':>7s} {'prom':>6s} {'k':>4s} {'sec':>6s}")
        for way in ways:
            V = np.array([cifar_parts(w, way, s) for s in PRACTICE_SEEDS]).mean(0)
            J = [json.loads(cifar_file(w, way, s).read_text()) for s in PRACTICE_SEEDS]
            pr = np.mean([len(j.get("promotions", j.get("caught", []))) for j in J])
            fk = np.mean([j.get("final_k", 1) for j in J])
            nll = np.mean([j.get("preq_nll", 0) for j in J])
            sc = np.mean([j.get("sec", 0) for j in J])
            print(f"{way:14s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {V[2]:7.2f} {nll:7.4f} {pr:6.1f} {fk:4.1f} {sc:6.1f}")


def insects_v19_job(job):
    stream_name, way, seed, save_probs = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        return f"{stream_name[:6]} {way:14s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom {len(z['promotions'])}  k {int(z['final_k'])}  {float(z['sec']):.1f} s"
    if way == "together":
        build_together_insects(stream_name, seed)
        z = np.load(p)
        return f"{stream_name[:6]} {way:14s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom 0  k 2  {float(z['sec']):.1f} s"

    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    right = np.zeros(len(X), bool)
    probs_out = np.zeros((len(X), 10), np.float16) if save_probs else None
    nll_sum, grad_steps = 0.0, 0

    if way in ARCH_SPECS:
        start, relive, _ = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
        learner = DualBankLearner(way, start, relive, 33, 10, eps=0.02, delta=0.15, scout_win=400, dtype=np.float32, chance_classes=6)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            p_pred = learner.probs(x1)
            right[a:a + NEW] = p_pred.argmax(1) == y1
            learner.step(x1, y1)
        proms = np.array(learner.promotions)
        final_k = len(learner.bank)
        grad_steps = learner.total_grad_steps
        nll_sum = learner.nll_sum
    elif way == "recent_twice":
        s1, r1, d1 = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
        s2, r2, d2 = (np.random.default_rng([seed, k, 12]) for k in (11, 12, 18))
        b1 = V17.CleanInsects(s1, r1, d1, 33, len(X) + NEW, "recent")
        b2 = V17.CleanInsects(s2, r2, d2, 33, len(X) + NEW, "recent")
        idx_y = np.arange(NEW)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            p_mix = 0.5 * (net_probs(b1.net, x1) + net_probs(b2.net, x1))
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
            p_pred = net_probs(brain.net, x1)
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
        preq_nll=np.array(round(nll_sum / len(X), 5)),
        sec=np.array(sec),
    )
    if save_probs:
        save_kw["probs"] = probs_out
    np.savez_compressed(p, **save_kw)
    return f"{stream_name[:6]} {way:14s} {seed}  from_first {100 * right.mean():5.2f}  whole {100 * right[I.START:].mean():5.2f}  prom {len(proms)}  k {final_k}  {sec:.1f} s"


def build_together_insects(stream_name, seed, half=10):
    p = insects_file(stream_name, "together", seed)
    if p.exists():
        return
    _, y = I.stream(stream_name, I.READY)
    za = np.load(insects_file(stream_name, "long", seed))
    zb = np.load(insects_file(stream_name, "recent", seed))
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


def insects_practice(workers):
    ways = ["long", "recent", "scouts_only"] + [w for w in ARCH_SPECS if w != "scouts_only"]
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.PRACTICE, w, 1190, False) for w in ways]
        for line in ex.map(insects_v19_job, jobs):
            print(line, flush=True)


def cifar_race(workers, winner_way, ways_csv):
    V17.ensure_seen(RACE_SEEDS, offset=700)
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    first = [w for w in ways if w not in ("recent_best", "together")]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(w, way, s, (way == "long" and "together" in ways), None) for s in RACE_SEEDS for w in WORLDS for way in first]
        for j, sec in ex.map(run_cifar_job, jobs1):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[2]}  {sec:.1f} s", flush=True)
        if "recent_best" in ways:
            jobs2 = [(w, "recent_best", s, ("together" in ways), "long") for s in RACE_SEEDS for w in WORLDS]
            for j, sec in ex.map(run_cifar_job, jobs2):
                print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[2]}  {sec:.1f} s", flush=True)
        if "together" in ways:
            for s in RACE_SEEDS:
                for w in WORLDS:
                    build_together_cifar(w, s)
    cifar_show(winner_way, ways_csv)


def cifar_show(winner_way, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    rivals = [w for w in ways if w != winner_way]
    for w in WORLDS:
        V = {way: np.array([cifar_parts(w, way, s) for s in RACE_SEEDS]) for way in ways}
        print(f"\n{eyes_tag()}, {w}, 8 nets (seeds 700-707):")
        print(f"{'':38s}" + "".join(f"{way:>14s}" for way in ways))
        for i, name in enumerate(NAMES):
            print(f"{name:38s}" + "".join(f"{V[way][:, i].mean():14.2f}" for way in ways))
        J_info = {way: [json.loads(cifar_file(w, way, s).read_text()) for s in RACE_SEEDS] for way in ways}
        print(f"{'preq_nll':38s}" + "".join(f"{np.mean([j.get('preq_nll', 0) for j in J_info[way]]):14.4f}" for way in ways))
        print(f"{'grad_steps':38s}" + "".join(f"{np.mean([j.get('grad_steps', 0) for j in J_info[way]]):14.0f}" for way in ways))
        print(f"{'promotions/signs':38s}" + "".join(f"{np.mean([len(j.get('promotions', j.get('caught', []))) for j in J_info[way]]):14.1f}" for way in ways))
        print(f"{'final_k':38s}" + "".join(f"{np.mean([j.get('final_k', 1) for j in J_info[way]]):14.1f}" for way in ways))
        print(f"{'sec/life':38s}" + "".join(f"{np.mean([j.get('sec', 0) for j in J_info[way]]):14.1f}" for way in ways))
        for rv in rivals:
            parts_str = []
            for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                m, lo, hi = V17.ci99(V[winner_way][:, idx] - V[rv][:, idx])
                tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")
            print(f"  {winner_way} minus {rv:14s}: " + "  |  ".join(parts_str))


def insects_race(workers, winner_way, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    first = [w for w in ways if w != "together"]
    need_probs = "together" in ways
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.RACE, w, s, need_probs and w in ("long", "recent")) for w in first for s in INSECTS_RACE_SEEDS]
        for line in ex.map(insects_v19_job, jobs):
            print(line, flush=True)
    if "together" in ways:
        for s in INSECTS_RACE_SEEDS:
            print(insects_v19_job((I.RACE, "together", s, False)), flush=True)
    insects_show(winner_way, ways_csv)


def insects_show(winner_way, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    y = np.unique(np.loadtxt(I.DATA / f"{I.RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(insects_file(I.RACE, w, s))["right"] for s in INSECTS_RACE_SEEDS]) * 100. for w in ways}
    S_sec = {w: round(float(np.mean([float(np.load(insects_file(I.RACE, w, s))["sec"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    P_cnt = {w: round(float(np.mean([len(np.load(insects_file(I.RACE, w, s))["promotions"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    K_cnt = {w: round(float(np.mean([int(np.load(insects_file(I.RACE, w, s))["final_k"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    NLL = {w: round(float(np.mean([float(np.load(insects_file(I.RACE, w, s))["preq_nll"]) for s in INSECTS_RACE_SEEDS])), 4) for w in ways}
    GS = {w: int(np.mean([int(np.load(insects_file(I.RACE, w, s))["grad_steps"]) for s in INSECTS_RACE_SEEDS])) for w in ways}
    print("\nMean sec/life:", S_sec, "| prom:", P_cnt, "| final_k:", K_cnt)
    print("Mean preq_nll:", NLL, "| grad_steps:", GS)
    at = np.arange(n)
    rivals = [w for w in ways if w != winner_way]
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>14s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():14.2f}" for w in ways))
        for b in rivals:
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V[winner_way] - V[b]
                nets = D[:, m].mean(1)
                blk = at // I.BLOCK
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                m1, a1, b1 = V17.ci99(nets, 0)
                _, a2, b2 = V17.ci99(blocks, 1)
                word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
            print(f"  {winner_way} - {b:12s}: " + " | ".join(out))


def selftest():
    rng = np.random.default_rng(42)
    x = rng.standard_normal((6, 20))
    y = rng.integers(0, 10, 6)
    w = rng.uniform(0.1, 1.0, 6)
    w /= w.sum()
    ctx = FullNetContext(Net(np.random.default_rng(1), (20, 16, 10)), 20, RingBuffer(20, 20))
    anchor_P = [p + 0.05 * rng.standard_normal(p.shape) for p in ctx.net.P]
    wd_t, wd_h = 2e-3, 1e-2
    grads = ctx.grads_reg(x, y, w, wd_trunk=wd_t, wd_head=wd_h, anchor_P=anchor_P)

    def loss_fn():
        p = ctx.probs(x)
        ce = float(-np.sum(w * np.log(np.maximum(p[np.arange(len(y)), y], 1e-30))))
        reg_t = 0.5 * wd_t * (np.sum((ctx.net.P[0] - anchor_P[0]) ** 2) + np.sum((ctx.net.P[1] - anchor_P[1]) ** 2))
        reg_h = 0.5 * wd_h * np.sum(ctx.net.P[2] ** 2)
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

    # Sleeping context freeze & 5-step warmup gate check
    lrn = DualBankLearner("bank_full", np.random.default_rng(7), np.random.default_rng(8), 20, 10, eps=0.02, delta=0.15, scout_win=20)
    for step in range(130):
        xb = rng.standard_normal((2, 20)).astype(np.float32)
        yb = rng.integers(0, 10, 2)
        lrn.step(xb, yb)
    c1 = lrn.bank[0].clone(fresh_adam=False, buf=make_ctx_buffer("res1000", 20, np.float32, lrn.buf_rng))
    lrn.bank.append(c1)
    lrn.occ = np.append(lrn.occ, 1.0)
    lrn.age.append(0)
    lrn.pi_route = np.array([0.05, 0.90, 0.05])
    lrn.log_w = np.log(lrn.pi_route)
    snap_P = [p.copy() for p in lrn.bank[0].net.P]
    snap_M = [m.copy() for m in lrn.bank[0].net.M]
    snap_t = lrn.bank[0].net.t
    lrn._trigger_fast_scout(lrn.bank[1])
    for step in range(4):
        xb = rng.standard_normal((2, 20)).astype(np.float32)
        yb = rng.integers(0, 10, 2)
        lrn.step(xb, yb)
        assert not lrn._fast_ready(), "fast_scout leaked before 5 warmup steps"
    print("WARMUP_GATE PASS")
    for p0, p1 in zip(snap_P, lrn.bank[0].net.P):
        assert np.array_equal(p0, p1), "sleeping bank[0] weights mutated!"
    for m0, m1 in zip(snap_M, lrn.bank[0].net.M):
        assert np.array_equal(m0, m1), "sleeping bank[0] Adam M mutated!"
    assert snap_t == lrn.bank[0].net.t, "sleeping bank[0] Adam t mutated!"
    print("FREEZE_CHECK PASS")

    # HybridBuffer check
    hb = HybridBuffer(5, 5, 4, np.float32, np.random.default_rng(1))
    for k in range(12):
        hb.add_batch(np.full((1, 4), float(k), np.float32), np.array([k % 6]))
    assert hb.n == 10 and hb.recent.n == 5 and hb.res.n == 5
    bx, by = hb.sample(np.random.default_rng(2), 16)
    assert bx.shape == (16, 4) and by.shape == (16,)

    # scouts_only check
    so = DualBankLearner("scouts_only", np.random.default_rng(3), np.random.default_rng(4), 20, 10, eps=0.02, delta=0.15, scout_win=20)
    for step in range(150):
        xb = rng.standard_normal((2, 20)).astype(np.float32)
        yb = rng.integers(0, 10, 2)
        _ = so.probs(xb)
        so.step(xb, yb)
    assert len(so.bank) == 0 and so.seen == 300
    print("SCOUTS_ONLY PASS")
    print("SELFTEST ALL PASS")


def bitcheck():
    V17.ensure_seen([920], fixed=900)
    r1 = V17.cifar_life("turned", "long", 920, margin=0.0)
    r2 = cifar_v17_with_probs("turned", "long", 920, save_probs=False)
    ok = (r1["right"] == r2["right"]) and (r1["caught"] == r2["caught"])
    print("BIT_IDENTITY", ok)
    assert ok


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "bitcheck":
        bitcheck()
    elif cmd == "practice":
        cifar_practice(int(sys.argv[2]))
    elif cmd == "insects_practice":
        insects_practice(int(sys.argv[2]))
    elif cmd == "race":
        cifar_race(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "show":
        cifar_show(sys.argv[2], sys.argv[3])
    elif cmd == "insects_race":
        insects_race(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "insects_show":
        insects_show(sys.argv[2], sys.argv[3])
