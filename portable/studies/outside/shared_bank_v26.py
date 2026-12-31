"""Shared Brain + Tiny Reversible Context Codes (design/memory_outside_v26.md).
  python shared_bank_v26.py selftest
  python shared_bank_v26.py practice_all 4
  EYES= | self | blind python shared_bank_v26.py race 4 <rehearse_tag> <coherent_flag>
  EYES= | self | blind python shared_bank_v26.py show
  python shared_bank_v26.py insects_race 4 <rehearse_tag> <coherent_flag>
  python shared_bank_v26.py insects_show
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
import bank_v20 as B20  # noqa: E402
import bank_v21 as B21  # noqa: E402
import calm  # noqa: E402
import clean_v17 as V17  # noqa: E402
import insects as I  # noqa: E402
import numpy as np  # noqa: E402
import rivals as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / "output" / "outside_v26"
INSECTS_OUT = ROOT / "output" / "outside_v26_insects"
V19_OUT = ROOT / "output" / "outside_v19"
V21_OUT = ROOT / "output" / "outside_v21"

WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, OLD, LOOK = R.NEW, R.OLD, R.LOOK
PRACTICE_SEEDS = range(920, 924)
RACE_SEEDS = range(750, 758)
INSECTS_RACE_SEEDS = range(1500, 1508)
NAMES = V17.NAMES

CIFAR_RACE_WAYS = (
    "long",
    "recent_best",
    "together",
    "bank_v21",
    "shared_compact_f",
    "shared_lora_f",
    "shared_lora_r",
)
INSECTS_RACE_WAYS = (
    "long",
    "plain",
    "recent",
    "bank_v21",
    "shared_compact_f",
    "shared_compact_r",
    "shared_lora_f",
)

REHEARSE_SPECS = {
    "r1": dict(every=64, lr_trunk=1e-4, lr_align=2e-4),
    "r2": dict(every=128, lr_trunk=3e-5, lr_align=1e-4),
}


def eyes_tag():
    return calm.HOME.name


def cifar_file(world, way, seed, base=OUT_BASE):
    return base / eyes_tag() / world / way / f"{seed}.json"


def cifar_probs_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}_probs.npz"


def insects_file(stream_name, way, seed, base=INSECTS_OUT):
    return base / stream_name / way / f"{seed}.npz"


def full_net_param_count(d_in, n_classes=10, d_hid=128):
    return d_in * d_hid + d_hid + d_hid * n_classes + n_classes


class SharedTrunk:
    """Shared feature trunk (W, b) or (W, b, U0, c0) with Adam state."""

    def __init__(self, rng, d_in, d_hid=128, n_out=10, include_head=False, lr=1e-3):
        self.include_head = include_head
        self.P = [
            rng.standard_normal((d_in, d_hid)) * np.sqrt(2.0 / d_in),
            np.zeros(d_hid, dtype=np.float64),
        ]
        if include_head:
            self.P.extend([
                rng.standard_normal((d_hid, n_out)) * np.sqrt(1.0 / d_hid),
                np.zeros(n_out, dtype=np.float64),
            ])
        self.M = [np.zeros_like(p) for p in self.P]
        self.V = [np.zeros_like(p) for p in self.P]
        self.t = 0
        self.lr = lr

    def n_params(self):
        return sum(int(p.size) for p in self.P)

    def step_adam(self, grads, lr=None):
        self.t += 1
        use_lr = self.lr if lr is None else lr
        b1 = 1.0 - 0.9 ** self.t
        b2 = 1.0 - 0.999 ** self.t
        for i, g in enumerate(grads):
            self.M[i] += 0.1 * (g - self.M[i])
            self.V[i] += 0.001 * (g * g - self.V[i])
            self.P[i] -= use_lr * (self.M[i] / b1) / (np.sqrt(self.V[i] / b2) + 1e-8)


class BaseSharedContext:
    """Common Adam, cloning, and disjoint audit-buffer logic for shared-trunk context codes."""
    ADAPTER_COUNT = 0

    def __init__(self, trunk, d_in, d_hid, n_out, buf, dtype=np.float32):
        self.trunk = trunk
        self.d_in = d_in
        self.d_hid = d_hid
        self.n_out = n_out
        self.buf = buf
        self.dtype = dtype
        self.audit_buf = B19.RingBuffer(64, d_in, dtype)
        self.grad_steps = 0
        self.P = []
        self.M = []
        self.V = []
        self.t = 0

    def n_params(self):
        return sum(int(p.size) for p in self.P)

    def _init_adam(self):
        self.M = [np.zeros_like(p) for p in self.P]
        self.V = [np.zeros_like(p) for p in self.P]
        self.t = 0

    def apply_ctx_adam(self, c_grads, lr_adapter=2e-3, lr_head=1e-3):
        self.t += 1
        b1 = 1.0 - 0.9 ** self.t
        b2 = 1.0 - 0.999 ** self.t
        for i, g in enumerate(c_grads):
            lr = lr_adapter if i < self.ADAPTER_COUNT else lr_head
            self.M[i] += 0.1 * (g - self.M[i])
            self.V[i] += 0.001 * (g * g - self.V[i])
            self.P[i] -= lr * (self.M[i] / b1) / (np.sqrt(self.V[i] / b2) + 1e-8)

    def learn(
        self,
        x,
        y,
        w,
        train_trunk=False,
        train_ctx=True,
        lr_trunk=None,
        lr_adapter=2e-3,
        lr_head=1e-3,
        wd_adapter=0.0,
        wd_head=0.0,
        anchor_P=None,
    ):
        c_grads, t_grads = self.grads(
            x, y, w, train_trunk=train_trunk,
            wd_adapter=wd_adapter, wd_head=wd_head, anchor_P=anchor_P,
        )
        if train_ctx:
            self.apply_ctx_adam(c_grads, lr_adapter=lr_adapter, lr_head=lr_head)
        if train_trunk and t_grads is not None:
            self.trunk.step_adam(t_grads, lr=lr_trunk)
        self.grad_steps += 1


class CompactContext(BaseSharedContext):
    """FiLM (dg, db) + Rank-4 Head Delta (Ph, Qh, dc) = 818 params/ctx (2.39% CIFAR, 14.50% INSECTS)."""
    ADAPTER_COUNT = 2  # dg, db; Ph, Qh, dc also use lr_head=2e-3 in steady mode

    def __init__(self, trunk, rng, d_in, d_hid=128, n_out=10, head_rank=4, buf=None, dtype=np.float32):
        super().__init__(trunk, d_in, d_hid, n_out, buf, dtype)
        self.head_rank = head_rank
        self.P = [
            np.zeros(d_hid, dtype=np.float64),
            np.zeros(d_hid, dtype=np.float64),
            rng.standard_normal((d_hid, head_rank)) * 0.02,
            np.zeros((head_rank, n_out), dtype=np.float64),
            np.zeros(n_out, dtype=np.float64),
        ]
        self._init_adam()

    def probs(self, x):
        W, b, U0, c0 = self.trunk.P
        dg, db, Ph, Qh, dc = self.P
        z = (x @ W + b) * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        s = h @ (U0 + Ph @ Qh) + (c0 + dc)
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def grads(self, x, y, w, train_trunk=False, wd_adapter=0.0, wd_head=0.0, anchor_P=None):
        W, b, U0, c0 = self.trunk.P
        dg, db, Ph, Qh, dc = self.P
        z0 = x @ W + b
        z = z0 * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        U_eff = U0 + Ph @ Qh
        s = h @ U_eff + (c0 + dc)
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1.0
        p *= w[:, None]

        g_U_eff = h.T @ p
        g_c_raw = p.sum(0)
        g_dc = g_c_raw.copy()
        g_Ph = g_U_eff @ Qh.T
        g_Qh = Ph.T @ g_U_eff
        dh = (p @ U_eff.T) * (z > 0.0)
        g_db = dh.sum(0)
        g_dg = (dh * z0).sum(0)

        if wd_adapter and anchor_P is not None:
            g_dg = g_dg + wd_adapter * (dg - anchor_P[0])
            g_db = g_db + wd_adapter * (db - anchor_P[1])
        if wd_head and anchor_P is not None:
            g_Ph = g_Ph + wd_head * (Ph - anchor_P[2])
            g_Qh = g_Qh + wd_head * (Qh - anchor_P[3])
            g_dc = g_dc + wd_head * (dc - anchor_P[4])

        c_grads = [g_dg, g_db, g_Ph, g_Qh, g_dc]
        if train_trunk:
            dz0 = dh * (1.0 + dg)
            t_grads = [x.T @ dz0, dz0.sum(0), g_U_eff, g_c_raw]
        else:
            t_grads = None
        return c_grads, t_grads

    def clone(self, fresh_adam=True, buf=None):
        obj = CompactContext.__new__(CompactContext)
        obj.trunk = self.trunk
        obj.d_in, obj.d_hid, obj.n_out = self.d_in, self.d_hid, self.n_out
        obj.head_rank, obj.dtype = self.head_rank, self.dtype
        obj.buf = buf if buf is not None else B19.RingBuffer(20, self.d_in, self.dtype)
        obj.audit_buf = B19.RingBuffer(64, self.d_in, self.dtype)
        obj.grad_steps = 0
        obj.P = [p.copy() for p in self.P]
        if fresh_adam:
            obj._init_adam()
        else:
            obj.M = [m.copy() for m in self.M]
            obj.V = [v.copy() for v in self.V]
            obj.t = self.t
        return obj


class FiLMHeadContext(BaseSharedContext):
    """FiLM (dg, db) + Head (U, c) = 1,546 params/ctx (4.52% CIFAR)."""
    ADAPTER_COUNT = 2  # dg, db

    def __init__(self, trunk, rng, d_in, d_hid=128, n_out=10, buf=None, dtype=np.float32):
        super().__init__(trunk, d_in, d_hid, n_out, buf, dtype)
        self.P = [
            np.zeros(d_hid, dtype=np.float64),
            np.zeros(d_hid, dtype=np.float64),
            rng.standard_normal((d_hid, n_out)) * np.sqrt(1.0 / d_hid),
            np.zeros(n_out, dtype=np.float64),
        ]
        self._init_adam()

    def probs(self, x):
        W, b = self.trunk.P
        dg, db, U, c = self.P
        z = (x @ W + b) * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def grads(self, x, y, w, train_trunk=False, wd_adapter=0.0, wd_head=0.0, anchor_P=None):
        W, b = self.trunk.P
        dg, db, U, c = self.P
        z0 = x @ W + b
        z = z0 * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1.0
        p *= w[:, None]

        g_U = h.T @ p
        g_c = p.sum(0)
        dh = (p @ U.T) * (z > 0.0)
        g_db = dh.sum(0)
        g_dg = (dh * z0).sum(0)

        if wd_adapter and anchor_P is not None:
            g_dg = g_dg + wd_adapter * (dg - anchor_P[0])
            g_db = g_db + wd_adapter * (db - anchor_P[1])
        if wd_head and anchor_P is not None:
            g_U = g_U + wd_head * (U - anchor_P[2])
            g_c = g_c + wd_head * (c - anchor_P[3])

        c_grads = [g_dg, g_db, g_U, g_c]
        if train_trunk:
            dz0 = dh * (1.0 + dg)
            t_grads = [x.T @ dz0, dz0.sum(0)]
        else:
            t_grads = None
        return c_grads, t_grads

    def clone(self, fresh_adam=True, buf=None):
        obj = FiLMHeadContext.__new__(FiLMHeadContext)
        obj.trunk = self.trunk
        obj.d_in, obj.d_hid, obj.n_out = self.d_in, self.d_hid, self.n_out
        obj.dtype = self.dtype
        obj.buf = buf if buf is not None else B19.RingBuffer(20, self.d_in, self.dtype)
        obj.audit_buf = B19.RingBuffer(64, self.d_in, self.dtype)
        obj.grad_steps = 0
        obj.P = [p.copy() for p in self.P]
        if fresh_adam:
            obj._init_adam()
        else:
            obj.M = [m.copy() for m in self.M]
            obj.V = [v.copy() for v in self.V]
            obj.t = self.t
        return obj


class LoRAFiLMContext(BaseSharedContext):
    """Rank-8 Input LoRA (A, B) + FiLM (dg, db) + Head (U, c) = 4,618 params CIFAR / 2,834 INSECTS."""
    ADAPTER_COUNT = 4  # A, B, dg, db

    def __init__(self, trunk, rng, d_in, d_hid=128, n_out=10, rank=8, buf=None, dtype=np.float32):
        super().__init__(trunk, d_in, d_hid, n_out, buf, dtype)
        self.rank = rank
        self.P = [
            rng.standard_normal((d_in, rank)) * 0.02,
            np.zeros((rank, d_hid), dtype=np.float64),
            np.zeros(d_hid, dtype=np.float64),
            np.zeros(d_hid, dtype=np.float64),
            rng.standard_normal((d_hid, n_out)) * np.sqrt(1.0 / d_hid),
            np.zeros(n_out, dtype=np.float64),
        ]
        self._init_adam()

    def probs(self, x):
        W, b = self.trunk.P
        A, B, dg, db, U, c = self.P
        z = (x @ W + b + (x @ A) @ B) * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def grads(self, x, y, w, train_trunk=False, wd_adapter=0.0, wd_head=0.0, anchor_P=None):
        W, b = self.trunk.P
        A, B, dg, db, U, c = self.P
        r = x @ A
        z0 = x @ W + b + r @ B
        z = z0 * (1.0 + dg) + db
        h = np.maximum(z, 0.0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1.0
        p *= w[:, None]

        g_U = h.T @ p
        g_c = p.sum(0)
        dh = (p @ U.T) * (z > 0.0)
        g_db = dh.sum(0)
        g_dg = (dh * z0).sum(0)
        dz0 = dh * (1.0 + dg)
        g_B = r.T @ dz0
        g_A = x.T @ (dz0 @ B.T)

        if wd_adapter and anchor_P is not None:
            g_A = g_A + wd_adapter * (A - anchor_P[0])
            g_B = g_B + wd_adapter * (B - anchor_P[1])
            g_dg = g_dg + wd_adapter * (dg - anchor_P[2])
            g_db = g_db + wd_adapter * (db - anchor_P[3])
        if wd_head and anchor_P is not None:
            g_U = g_U + wd_head * (U - anchor_P[4])
            g_c = g_c + wd_head * (c - anchor_P[5])

        c_grads = [g_A, g_B, g_dg, g_db, g_U, g_c]
        if train_trunk:
            t_grads = [x.T @ dz0, dz0.sum(0)]
        else:
            t_grads = None
        return c_grads, t_grads

    def clone(self, fresh_adam=True, buf=None):
        obj = LoRAFiLMContext.__new__(LoRAFiLMContext)
        obj.trunk = self.trunk
        obj.d_in, obj.d_hid, obj.n_out = self.d_in, self.d_hid, self.n_out
        obj.rank, obj.dtype = self.rank, self.dtype
        obj.buf = buf if buf is not None else B19.RingBuffer(20, self.d_in, self.dtype)
        obj.audit_buf = B19.RingBuffer(64, self.d_in, self.dtype)
        obj.grad_steps = 0
        obj.P = [p.copy() for p in self.P]
        if fresh_adam:
            obj._init_adam()
        else:
            obj.M = [m.copy() for m in self.M]
            obj.V = [v.copy() for v in self.V]
            obj.t = self.t
        return obj


class SharedBankLearner:
    """v21 Sticky-HMM + Sparse Dual-Speed Control Plane over One Shared Trunk + Tiny Reversible Context Codes."""
    K_MAX = 7
    DELAY = 10
    EMA_FAST_ALPHA = 0.15
    SURPRISE_THR = 0.45
    SURPRISE_STREAK = 5
    TRIGGER_COOLDOWN = 80
    FAST_BURST_STEPS = 25
    FAST_BURST_M = 6
    FAST_DEACT_STEPS = 80
    FAST_DEACT_MASS = 0.30
    WARMUP_STEPS = 5

    def __init__(
        self,
        arch,
        start_rng,
        relive_rng,
        d_in,
        n_classes,
        rehearse=False,
        rehearse_every=128,
        lr_trunk=3e-5,
        lr_align=1e-4,
        coherent_prom=False,
        eps=0.02,
        delta=0.15,
        scout_win=20,
        dtype=np.float32,
        chance_classes=None,
    ):
        self.arch = arch
        self.rehearse = rehearse
        self.rehearse_every = rehearse_every
        self.lr_trunk = lr_trunk
        self.lr_align = lr_align
        self.coherent_prom = coherent_prom
        self.relive = relive_rng
        self.buf_rng = np.random.default_rng(int(relive_rng.integers(0, 2**31 - 1)))
        self.d_in = d_in
        self.n_classes = n_classes
        self.chance_classes = chance_classes or n_classes
        self.eps = eps
        self.delta = delta
        self.scout_win = scout_win
        self.dtype = dtype

        buf0 = B19.make_ctx_buffer("res1000", d_in, dtype, self.buf_rng)
        if arch == "compact":
            self.trunk = SharedTrunk(start_rng, d_in, 128, n_classes, include_head=True, lr=1e-3)
            c0 = CompactContext(self.trunk, start_rng, d_in, 128, n_classes, head_rank=4, buf=buf0, dtype=dtype)
        elif arch == "film":
            self.trunk = SharedTrunk(start_rng, d_in, 128, n_classes, include_head=False, lr=1e-3)
            c0 = FiLMHeadContext(self.trunk, start_rng, d_in, 128, n_classes, buf=buf0, dtype=dtype)
        elif arch == "lora":
            self.trunk = SharedTrunk(start_rng, d_in, 128, n_classes, include_head=False, lr=1e-3)
            c0 = LoRAFiLMContext(self.trunk, start_rng, d_in, 128, n_classes, rank=8, buf=buf0, dtype=dtype)
        else:
            raise ValueError(arch)

        self.bank = [c0]
        self.steady_scout = None
        self.fast_scout = None
        self.fast_active = False
        self.fast_anchor_P = None
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_triggers = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None
        self.steady_ll_slow = None
        self.steady_ll_fast = None
        self.surprise_streak = 0
        self.fast_surprise_streak = 0
        self.last_fast_trigger_t = -10**9

        self.pi_route = np.array([1.0], dtype=float)
        self.occ = np.array([1.0], dtype=float)
        self.age = [0]
        self.seen = 0
        self.t = 0
        self.trunk_frozen = False
        self.trunk_steps = 0
        self.audit_accepts = 0
        self.max_audit_dnll = 0.0
        self.audit_dnlls = []

        self.last_200 = B19.RingBuffer(200, d_in, dtype)
        self.recent_clean = B19.RingBuffer(12, d_in, dtype)
        self.stage = deque()
        self.ema_adv = 0.0
        self.reanchor_streak = 0
        self.win_steady_advs = []
        self.win_fast_advs = []
        self.win_steady_lls = []
        self.win_fast_lls = []
        self.win_k_lls = []
        self.win_streak = 0
        self.win_steps = 50
        self.n_consec = 2
        self.min_occ_age = 500
        self.prom_cooldown = 100
        self.last_prom_t = -10**9
        self.promotions = []
        self.total_grad_steps = 0
        self.nll_sum = 0.0
        self.peak_k = 1
        self.ever_fast = False

    def _fast_ready(self):
        return self.fast_active and self.fast_steps >= self.WARMUP_STEPS

    def _active_models(self):
        ms = list(self.bank)
        if self.steady_scout is not None:
            ms.append(self.steady_scout)
        if self._fast_ready():
            ms.append(self.fast_scout)
        return ms

    def probs(self, x):
        models = self._active_models()
        w = self.pi_route
        out = np.zeros((len(x), self.n_classes), dtype=float)
        for k, m in enumerate(models):
            out += w[k] * m.probs(x)
        return out

    def says(self, x):
        return self.probs(x).argmax(1)

    def _head_lr_steady(self):
        return 2e-3 if self.arch == "compact" else 1e-3

    def _train_ctx(self, ctx, x1, y1, min_buf, train_trunk, train_ctx):
        if ctx.buf.n >= min_buf:
            bx, by = ctx.buf.sample(self.relive, OLD)
            x = np.vstack([x1, bx])
            y = np.append(y1, by)
            w = np.append(np.full(len(y1), 0.5 / len(y1)), np.full(OLD, 0.5 / OLD))
        else:
            x, y, w = x1, y1, np.full(len(y1), 1.0 / len(y1))
        ctx.learn(
            x, y, w,
            train_trunk=train_trunk, train_ctx=train_ctx,
            lr_trunk=1e-3, lr_adapter=2e-3, lr_head=self._head_lr_steady(),
        )
        self.total_grad_steps += 1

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
            self.fast_scout.learn(
                x, y, w,
                train_trunk=False, train_ctx=True,
                lr_adapter=3e-3, lr_head=4e-3,
                wd_adapter=2e-3, wd_head=1e-2,
                anchor_P=self.fast_anchor_P,
            )
            self.total_grad_steps += 1

    def _trigger_fast_scout(self, source_ctx):
        fast_buf = B19.RingBuffer(200, self.d_in, self.dtype)
        fast_buf.copy_from(self.recent_clean)
        self.fast_scout = source_ctx.clone(fresh_adam=True, buf=fast_buf)
        self.fast_anchor_P = [p.copy() for p in self.fast_scout.P]
        self.fast_active = True
        self.ever_fast = True
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None
        self.fast_triggers += 1
        self.last_fast_trigger_t = self.t
        self.surprise_streak = 0
        self.fast_surprise_streak = 0

    def _deactivate_fast_scout(self):
        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
            self.pi_route /= max(self.pi_route.sum(), 1e-12)
        self.fast_active = False
        self.fast_scout = None
        self.fast_anchor_P = None
        self.fast_steps = 0
        self.fast_calm_streak = 0
        self.fast_ll_slow = None
        self.fast_ll_fast = None

    def _audit_nll(self, ctx):
        if ctx.audit_buf.n == 0:
            return None
        xa = ctx.audit_buf.x[:ctx.audit_buf.n]
        ya = ctx.audit_buf.y[:ctx.audit_buf.n]
        pa = ctx.probs(xa)
        return float(-np.log(np.maximum(pa[np.arange(len(ya)), ya], 0.01)).mean())

    def _consolidate_trunk(self, k_star):
        eligible = [j for j, c in enumerate(self.bank) if c.buf.n >= 32]
        if len(eligible) < 2:
            return

        # Pre-update held-out sleeping-context NLL audit
        sleeping = [j for j in range(len(self.bank)) if j != k_star and self.bank[j].audit_buf.n >= 8]
        pre_nll = {j: self._audit_nll(self.bank[j]) for j in sleeping}

        m = 16
        t_acc = [np.zeros_like(p) for p in self.trunk.P]
        c_grads_map = {}
        for j in eligible:
            bx, by = self.bank[j].buf.sample(self.relive, m)
            w = np.full(m, 1.0 / m)
            cg, tg = self.bank[j].grads(bx, by, w, train_trunk=True)
            c_grads_map[j] = cg
            for i, g in enumerate(tg):
                t_acc[i] += g / len(eligible)

        self.trunk.step_adam(t_acc, lr=self.lr_trunk)
        self.trunk_steps += 1
        self.total_grad_steps += 1
        for j in eligible:
            self.bank[j].apply_ctx_adam(c_grads_map[j], lr_adapter=self.lr_align, lr_head=self.lr_align)

        for j in sleeping:
            post = self._audit_nll(self.bank[j])
            dnll = post - pre_nll[j]
            self.audit_dnlls.append(dnll)
            if dnll > self.max_audit_dnll:
                self.max_audit_dnll = dnll

    def _promote(self, k_star, use_fast_winner):
        K = len(self.bank)
        evict_idx = None
        if K >= self.K_MAX:
            eligible = [k for k in range(K) if self.age[k] >= self.min_occ_age]
            if not eligible:
                return
            evict_idx = min(eligible, key=lambda k: self.occ[k])

        src = self.fast_scout if use_fast_winner else self.steady_scout
        new_buf = B19.make_ctx_buffer("res1000", self.d_in, self.dtype, self.buf_rng)
        seed_ring = self.fast_scout.buf if use_fast_winner else self.last_200
        new_buf.seed_from_ring(seed_ring)

        new_ctx = src.clone(fresh_adam=False, buf=new_buf)
        scout_mass = float(max(self.pi_route[K], self.pi_route[-1] if self._fast_ready() else 0.0))

        if self._fast_ready():
            self.pi_route = self.pi_route[:-1].copy()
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

        if len(self.bank) > self.peak_k:
            self.peak_k = len(self.bank)
        self.trunk_frozen = True

        old_buf = self.steady_scout.buf
        self.steady_scout = new_ctx.clone(fresh_adam=False, buf=old_buf)
        self.reanchor_streak = 0
        self.last_prom_t = self.t
        self.promotions.append(self.t)
        self.win_k_lls.clear()

    def step(self, x1, y1):
        idx_y = np.arange(len(y1))
        P_mix = self.probs(x1)
        self.nll_sum += float(-np.log(np.maximum(P_mix[idx_y, y1], 0.01)).sum())

        self.last_200.add_batch(x1, y1)
        self.recent_clean.add_batch(x1, y1)

        if self.steady_scout is None:
            self.bank[0].buf.add_batch(x1, y1)
            # Mature trunk with ctx[0] delta frozen at zero during Phase 0 warmup
            self._train_ctx(self.bank[0], x1, y1, min_buf=32, train_trunk=True, train_ctx=False)
            self.age[0] += 1
            self.seen += len(y1)
            self.t += 1
            if self.seen >= 200:
                self.steady_scout = self.bank[0].clone(fresh_adam=True, buf=B19.RingBuffer(self.scout_win, self.d_in, self.dtype))
                self.pi_route = np.array([1.0 - self.eps, self.eps], dtype=float)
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
        if not self.trunk_frozen and ((K >= 2) or (self.seen >= 1000 and self.pi_route[0] < 0.20)):
            self.trunk_frozen = True

        if self.pi_route[k_star] >= 0.50:
            if not self.trunk_frozen:
                # K==1 mature Phase 0: train shared trunk only, keeping ctx[0] delta at 0
                self._train_ctx(self.bank[k_star], x1, y1, min_buf=32, train_trunk=True, train_ctx=False)
            else:
                self._train_ctx(self.bank[k_star], x1, y1, min_buf=32, train_trunk=False, train_ctx=True)

        self.stage.append((self.t, x1, y1, k_star))
        if self.stage[0][0] <= self.t - self.DELAY:
            _, x_old, y_old, k_old = self.stage.popleft()
            if k_old < K and k_star == k_old and self.pi_route[k_star] >= 0.80:
                self.audit_accepts += 1
                # Route every 4th clean moment to disjoint audit_buf while < 64
                if (self.audit_accepts % 4 == 0) and self.bank[k_old].audit_buf.n < 64:
                    self.bank[k_old].audit_buf.add_batch(x_old, y_old)
                else:
                    self.bank[k_old].buf.add_batch(x_old, y_old)

        self.steady_scout.buf.add_batch(x1, y1)
        self._train_ctx(self.steady_scout, x1, y1, min_buf=2, train_trunk=False, train_ctx=True)

        cur_steady_ll = ll_steady / len(y1)
        if self.steady_ll_slow is None:
            self.steady_ll_slow = cur_steady_ll
            self.steady_ll_fast = cur_steady_ll
        else:
            if (not fast_ready) or self.pi_route[k_star] >= 0.50:
                self.steady_ll_slow = 0.99 * self.steady_ll_slow + 0.01 * cur_steady_ll
            self.steady_ll_fast = (1.0 - self.EMA_FAST_ALPHA) * self.steady_ll_fast + self.EMA_FAST_ALPHA * cur_steady_ll

        cooldown_ok = (self.t - self.last_fast_trigger_t) >= self.TRIGGER_COOLDOWN
        if self.fast_active:
            self.fast_scout.buf.add_batch(x1, y1)
            self._train_fast_scout(x1, y1)
            self.fast_steps += 1
            if self.fast_steps == self.WARMUP_STEPS:
                self.pi_route *= (1.0 - self.eps)
                self.pi_route = np.append(self.pi_route, self.eps)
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
            elif self.fast_steps >= self.FAST_DEACT_STEPS and cooldown_ok and self.fast_surprise_streak >= self.SURPRISE_STREAK and self.pi_route[k_star] < 0.85:
                self._deactivate_fast_scout()
                self._trigger_fast_scout(self.bank[k_star])
        else:
            surprised = (self.steady_ll_slow - self.steady_ll_fast >= self.SURPRISE_THR) and (self.pi_route[k_star] < 0.85)
            self.surprise_streak = self.surprise_streak + 1 if surprised else 0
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
            self.win_k_lls.clear()
            if self.pi_route[K] > self.eps:
                diff = self.pi_route[K] - self.eps
                self.pi_route[K] = self.eps
                self.pi_route[:K] += diff * (self.pi_route[:K] / max(self.pi_route[:K].sum(), 1e-12))

        ref_ll = max(ll_bank_mix, ll_bank_best)
        self.win_steady_advs.append((ll_steady - ref_ll) / len(y1))
        self.win_steady_lls.append(ll_steady / len(y1))
        self.win_k_lls.append(ll[:K] / len(y1))
        if fast_ready:
            self.win_fast_advs.append((ll_fast - ref_ll) / len(y1))
            self.win_fast_lls.append(ll_fast / len(y1))

        if len(self.win_steady_lls) >= self.win_steps:
            m_s_ll = float(np.mean(self.win_steady_lls))
            m_f_ll = float(np.mean(self.win_fast_lls)) if len(self.win_fast_lls) >= self.win_steps // 2 else -1e9
            if self.coherent_prom:
                mat = np.array(self.win_k_lls, dtype=float)
                coh_bank = float(mat.mean(axis=0).max())
                m_s_adv = m_s_ll - coh_bank
                m_f_adv = (m_f_ll - coh_bank) if m_f_ll > -1e8 else -1e9
            else:
                m_s_adv = float(np.mean(self.win_steady_advs))
                m_f_adv = float(np.mean(self.win_fast_advs)) if len(self.win_fast_advs) >= self.win_steps // 2 else -1e9

            self.win_steady_advs.clear()
            self.win_fast_advs.clear()
            self.win_steady_lls.clear()
            self.win_fast_lls.clear()
            self.win_k_lls.clear()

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

        if self.rehearse and self.trunk_frozen and len(self.bank) >= 2 and (self.t % self.rehearse_every == 0):
            self._consolidate_trunk(k_star)

        self.seen += len(y1)
        self.t += 1

    def param_report(self):
        full_p = full_net_param_count(self.d_in, self.n_classes, 128)
        trunk_p = self.trunk.n_params()
        ctx_p = self.bank[0].n_params()
        scouts = 1 + (1 if self.ever_fast else 0)
        total_peak = trunk_p + (self.peak_k + scouts) * ctx_p
        return dict(
            full_net_params=full_p,
            trunk_params=trunk_p,
            ctx_params=ctx_p,
            ctx_pct=round(100.0 * ctx_p / full_p, 2),
            peak_total_params=total_peak,
            peak_adam_floats=total_peak * 2,
            peak_total_pct_of_k_bank=round(100.0 * total_peak / max((self.peak_k + scouts) * full_p, 1), 2),
            replay_moments=self.peak_k * 1000 + self.scout_win + (200 if self.ever_fast else 0),
        )


def parse_way_spec(way, rehearse_tag="r2", coherent_flag=0):
    coh = bool(int(coherent_flag))
    if way in ("shared_compact_f", "shared_film_f", "shared_lora_f"):
        arch = way.split("_")[1]
        return dict(arch=arch, rehearse=False, rehearse_every=128, lr_trunk=0.0, lr_align=0.0, coherent_prom=coh)
    if way == "shared_lora_f_coh":
        return dict(arch="lora", rehearse=False, rehearse_every=128, lr_trunk=0.0, lr_align=0.0, coherent_prom=True)
    if way.endswith("_r1") or way.endswith("_r2") or way.endswith("_r"):
        parts = way.split("_")
        arch = parts[1]
        tag = parts[2] if parts[2] in REHEARSE_SPECS else rehearse_tag
        sp = REHEARSE_SPECS[tag]
        return dict(arch=arch, rehearse=True, rehearse_every=sp["every"], lr_trunk=sp["lr_trunk"], lr_align=sp["lr_align"], coherent_prom=coh)
    raise ValueError(way)


def cifar_v26_life(world, way, seed, rehearse_tag="r2", coherent_flag=0):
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

    sp = parse_way_spec(way, rehearse_tag=rehearse_tag, coherent_flag=coherent_flag)
    learner = SharedBankLearner(
        sp["arch"], start, relive, X.shape[1], 10,
        rehearse=sp["rehearse"], rehearse_every=sp["rehearse_every"],
        lr_trunk=sp["lr_trunk"], lr_align=sp["lr_align"],
        coherent_prom=sp["coherent_prom"],
        eps=0.02, delta=0.15, scout_win=20, dtype=X.dtype,
    )
    right = []
    for t in range(S):
        name = names[plan[int(np.searchsorted(ends, t, "right"))]]
        if t % LOOK == 0:
            right.append(100 * float((learner.says(X[:500]) == name[y[:500]]).mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = X[i], name[y[i]]
        learner.step(x1, y1)

    pr = learner.param_report()
    return dict(
        right=np.round(right, 2).tolist(),
        ends=ends.tolist(),
        promotions=learner.promotions,
        fast_triggers=learner.fast_triggers,
        final_k=len(learner.bank),
        peak_k=learner.peak_k,
        grad_steps=learner.total_grad_steps,
        trunk_steps=learner.trunk_steps,
        max_audit_dnll=round(float(learner.max_audit_dnll), 5),
        mean_audit_dnll=round(float(np.mean(learner.audit_dnlls)) if learner.audit_dnlls else 0.0, 5),
        preq_nll=round(learner.nll_sum / max(learner.seen, 1), 5),
        sec=round(time.time() - t0, 2),
        **pr,
    )


def build_together_cifar_v26(world, seed, half=10):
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
    world, way, seed, save_probs, borrow_way, rehearse_tag, coherent_flag = job
    p = cifar_file(world, way, seed)
    if p.exists() and (not save_probs or cifar_probs_file(world, way, seed).exists()):
        return job, round(json.loads(p.read_text()).get("sec", 0), 1)
    if way.startswith("shared_"):
        res = cifar_v26_life(world, way, seed, rehearse_tag=rehearse_tag, coherent_flag=coherent_flag)
    elif way == "bank_v21":
        res = B21.cifar_v21_life(world, way, seed)
    elif way == "together":
        sec = build_together_cifar_v26(world, seed)
        return job, sec
    else:
        borrowed = None
        if borrow_way is not None:
            borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
        orig_b19, orig_b20, orig_b21 = B19.OUT_BASE, B20.OUT_BASE, B21.OUT_BASE
        B19.OUT_BASE = OUT_BASE
        B20.OUT_BASE = OUT_BASE
        B21.OUT_BASE = OUT_BASE
        try:
            res = B19.cifar_v17_with_probs(world, way, seed, borrowed=borrowed, save_probs=save_probs)
        finally:
            B19.OUT_BASE, B20.OUT_BASE, B21.OUT_BASE = orig_b19, orig_b20, orig_b21
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def insects_v26_job(job):
    stream_name, way, seed, rehearse_tag, coherent_flag = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        tr = int(z["fast_triggers"]) if "fast_triggers" in z else 0
        dn = float(z["max_audit_dnll"]) if "max_audit_dnll" in z else 0.0
        return f"{stream_name[:6]} {way:18s} {seed}  whole {100 * z['right'][I.START:].mean():5.2f}  prom {len(z['promotions'])}  trig {tr}  k {int(z['final_k'])}  dnll {dn:.4f}  {float(z['sec']):.1f} s"

    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    right = np.zeros(len(X), bool)
    start, relive, drop = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))

    if way.startswith("shared_"):
        sp = parse_way_spec(way, rehearse_tag=rehearse_tag, coherent_flag=coherent_flag)
        learner = SharedBankLearner(
            sp["arch"], start, relive, 33, 10,
            rehearse=sp["rehearse"], rehearse_every=sp["rehearse_every"],
            lr_trunk=sp["lr_trunk"], lr_align=sp["lr_align"],
            coherent_prom=sp["coherent_prom"],
            eps=0.02, delta=0.15, scout_win=400, dtype=np.float32, chance_classes=6,
        )
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            right[a:a + NEW] = learner.probs(x1).argmax(1) == y1
            learner.step(x1, y1)
        proms = np.array(learner.promotions)
        final_k = len(learner.bank)
        peak_k = learner.peak_k
        grad_steps = learner.total_grad_steps
        tr = learner.fast_triggers
        nll = round(learner.nll_sum / len(X), 5)
        max_dnll = float(learner.max_audit_dnll)
        mean_dnll = float(np.mean(learner.audit_dnlls)) if learner.audit_dnlls else 0.0
        pr = learner.param_report()
        ctx_p, ctx_pct = pr["ctx_params"], pr["ctx_pct"]
        trunk_steps = learner.trunk_steps
    elif way == "bank_v21":
        learner = B21.SteadyTriggerBankLearner(way, start, relive, 33, 10, eps=0.02, delta=0.15, scout_win=400, dtype=np.float32, chance_classes=6)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            right[a:a + NEW] = learner.probs(x1).argmax(1) == y1
            learner.step(x1, y1)
        proms = np.array(learner.promotions)
        final_k = len(learner.bank)
        peak_k = final_k
        grad_steps = learner.total_grad_steps
        tr = learner.fast_triggers
        nll = round(learner.nll_sum / len(X), 5)
        max_dnll, mean_dnll, trunk_steps = 0.0, 0.0, 0
        ctx_p, ctx_pct = full_net_param_count(33, 10, 128), 100.0
    else:
        brain = V17.CleanInsects(start, relive, drop, 33, len(X) + NEW, way)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            right[a:a + NEW] = brain.says(x1) == y1
            brain.learn(x1, y1)
        proms = np.array(brain.caught)
        final_k, peak_k = 1, 1
        grad_steps, tr, nll = -1, 0, float("nan")
        max_dnll, mean_dnll, trunk_steps = 0.0, 0.0, 0
        ctx_p, ctx_pct = full_net_param_count(33, 10, 128), 100.0

    sec = round(time.time() - t0, 2)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        p,
        right=right,
        promotions=proms,
        final_k=np.array(final_k),
        peak_k=np.array(peak_k),
        grad_steps=np.array(grad_steps),
        trunk_steps=np.array(trunk_steps),
        fast_triggers=np.array(tr),
        max_audit_dnll=np.array(max_dnll),
        mean_audit_dnll=np.array(mean_dnll),
        ctx_params=np.array(ctx_p),
        ctx_pct=np.array(ctx_pct),
        preq_nll=np.array(nll),
        sec=np.array(sec),
    )
    return f"{stream_name[:6]} {way:18s} {seed}  whole {100 * right[I.START:].mean():5.2f}  prom {len(proms)}  trig {tr}  k {final_k}  dnll {max_dnll:.4f}  {sec:.1f} s"


def one_sided_95_lower(d):
    rng = np.random.default_rng(20261231)
    idx = rng.integers(0, len(d), (10_000, len(d)))
    s = d[idx].mean(1)
    return float(d.mean()), float(np.percentile(s, 5.0))


def practice_all(workers):
    orig_home = calm.HOME
    out_root = orig_home.parent
    p_ways = ("shared_compact_f", "shared_film_f", "shared_lora_f", "shared_lora_f_coh", "shared_lora_r1", "shared_lora_r2")
    cifar_summary = {}

    for eye_name in ("", "self", "blind"):
        calm.HOME = out_root / ("outside_cifar" if eye_name == "" else f"outside_cifar_{eye_name}")
        V17.ensure_seen(PRACTICE_SEEDS, fixed=900)
        with ProcessPoolExecutor(workers) as ex:
            jobs = [(w, way, s, False, None, "r2", 0) for s in PRACTICE_SEEDS for w in WORLDS for way in p_ways]
            for j, sec in ex.map(run_cifar_job, jobs):
                print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:18s} {j[2]}  {sec:.1f} s", flush=True)

        eye_lbl = "named" if eye_name == "" else eye_name
        for w in WORLDS:
            print(f"\n{eyes_tag()} {w} v26 practice (4 lives):")
            print(f"{'way':18s} {'whole':>7s} {'back':>7s} {'new':>7s} {'ctx%':>6s} {'dnll':>7s} {'prom':>5s} {'sec':>6s}")
            rows = {}
            for way, base in (("long", V19_OUT), ("bank_v21", V21_OUT)) + tuple((pw, OUT_BASE) for pw in p_ways):
                V = np.array([B20.cifar_parts_from_base(w, way, s, base) for s in PRACTICE_SEEDS]).mean(0)
                J = [json.loads(cifar_file(w, way, s, base=base).read_text()) for s in PRACTICE_SEEDS]
                cpct = np.mean([j.get("ctx_pct", 100.0) for j in J])
                dnll = np.max([j.get("max_audit_dnll", 0.0) for j in J])
                pr = np.mean([len(j.get("promotions", j.get("caught", []))) for j in J])
                sc = np.mean([j.get("sec", 0) for j in J])
                rows[way] = (V, cpct, dnll, pr, sc)
                print(f"{way:18s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {cpct:6.2f} {dnll:7.4f} {pr:5.1f} {sc:6.1f}")
            cifar_summary[(eye_lbl, w)] = rows

    calm.HOME = orig_home

    # Selection Rule 1: r1 vs r2
    r_scores = {}
    r_max_dnll = {}
    for r_tag in ("r1", "r2"):
        w_name = f"shared_lora_{r_tag}"
        r_scores[r_tag] = float(np.mean([cifar_summary[(e, w)][w_name][0][0] for e in ("named", "self", "blind") for w in WORLDS]))
        r_max_dnll[r_tag] = float(np.max([cifar_summary[(e, w)][w_name][2] for e in ("named", "self", "blind") for w in WORLDS]))
    safe_rs = [r for r in ("r1", "r2") if r_max_dnll[r] <= 0.05]
    sel_rehearse = max(safe_rs, key=lambda r: r_scores[r]) if safe_rs else "r2"

    # Selection Rule 2: coherent_prom ablation
    coh_diffs = [
        cifar_summary[(e, w)]["shared_lora_f_coh"][0][0] - cifar_summary[(e, w)]["shared_lora_f"][0][0]
        for e in ("named", "self", "blind") for w in WORLDS
    ]
    sel_coh = 1 if (np.mean(coh_diffs) >= 0.5 and min(coh_diffs) >= -0.5) else 0

    print("\n=== INSECTS PRACTICE (abrupt_balanced, 1190) ===", flush=True)
    ins_ways = ("long", "recent", "bank_v21", "shared_compact_f", "shared_compact_r1", "shared_compact_r2", "shared_lora_f")
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.PRACTICE, w, 1190, "r2", 0) for w in ins_ways]
        for line in ex.map(insects_v26_job, jobs):
            print(line, flush=True)
    ins_res = {}
    for w in ins_ways:
        z = np.load(insects_file(I.PRACTICE, w, 1190))
        ins_res[w] = (100.0 * float(z["right"][I.START:].mean()), float(z["sec"]))
    speedup = ins_res["long"][1] / max(ins_res["shared_compact_f"][1], 1e-6)
    print(f"INSECTS abrupt_balanced: shared_compact_f={ins_res['shared_compact_f'][0]:.2f} ({ins_res['shared_compact_f'][1]:.1f}s) vs long={ins_res['long'][0]:.2f} ({ins_res['long'][1]:.1f}s) -> speedup={speedup:.2f}x", flush=True)

    # Practice Gate check
    gate_cifar = False
    for cand in ("shared_compact_f", "shared_lora_f", f"shared_lora_{sel_rehearse}"):
        ok = True
        for w in WORLDS:
            cv, bv, lv = cifar_summary[("named", w)][cand][0], cifar_summary[("named", w)]["bank_v21"][0], cifar_summary[("named", w)]["long"][0]
            if (bv[0] - cv[0] > 2.0) or (bv[1] - cv[1] > 2.0):
                ok = False
        if cifar_summary[("named", "many")][cand][0][1] - cifar_summary[("named", "many")]["long"][0][1] < 5.0:
            ok = False
        if ok:
            gate_cifar = True
    gate_ins = (ins_res["shared_compact_f"][0] > ins_res["long"][0]) and (speedup >= 4.0)
    gate_ok = gate_cifar and gate_ins

    print(f"SELECTED_REHEARSE={sel_rehearse} (r1={r_scores['r1']:.2f}/dnll={r_max_dnll['r1']:.4f}, r2={r_scores['r2']:.2f}/dnll={r_max_dnll['r2']:.4f})", flush=True)
    print(f"SELECTED_COHERENT={sel_coh} (mean_coh_diff={np.mean(coh_diffs):+.2f}, min_coh_diff={min(coh_diffs):+.2f})", flush=True)
    print(f"GATE_PASS: {gate_ok}", flush=True)
    if not gate_ok:
        sys.exit(2)


def cifar_race(workers, rehearse_tag="r2", coherent_flag=0):
    V17.ensure_seen(RACE_SEEDS, offset=750)
    first = [w for w in CIFAR_RACE_WAYS if w not in ("recent_best", "together")]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(w, way, s, (way == "long"), None, rehearse_tag, coherent_flag) for s in RACE_SEEDS for w in WORLDS for way in first]
        for j, sec in ex.map(run_cifar_job, jobs1):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:18s} {j[2]}  {sec:.1f} s", flush=True)
        jobs2 = [(w, "recent_best", s, True, "long", rehearse_tag, coherent_flag) for s in RACE_SEEDS for w in WORLDS]
        for j, sec in ex.map(run_cifar_job, jobs2):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:18s} {j[2]}  {sec:.1f} s", flush=True)
        for s in RACE_SEEDS:
            for w in WORLDS:
                build_together_cifar_v26(w, s)
    cifar_show()


def cifar_show():
    ways = CIFAR_RACE_WAYS
    shared_ways = ("shared_compact_f", "shared_lora_f", "shared_lora_r")
    for w in WORLDS:
        V = {way: np.array([B20.cifar_parts_from_base(w, way, s, OUT_BASE) for s in RACE_SEEDS]) for way in ways}
        J_info = {way: [json.loads(cifar_file(w, way, s).read_text()) for s in RACE_SEEDS] for way in ways}
        print(f"\n{eyes_tag()}, {w}, 8 nets (seeds 750-757):")
        print(f"{'':26s}" + "".join(f"{way:>17s}" for way in ways))
        for i, name in enumerate(NAMES):
            print(f"{name:26s}" + "".join(f"{V[way][:, i].mean():17.2f}" for way in ways))
        print(f"{'preq_nll':26s}" + "".join(f"{np.mean([j.get('preq_nll', 0) for j in J_info[way]]):17.4f}" for way in ways))
        print(f"{'ctx_params':26s}" + "".join(f"{np.mean([j.get('ctx_params', 34186) for j in J_info[way]]):17.0f}" for way in ways))
        print(f"{'ctx_pct%':26s}" + "".join(f"{np.mean([j.get('ctx_pct', 100.0) for j in J_info[way]]):17.2f}" for way in ways))
        print(f"{'peak_total_params':26s}" + "".join(f"{np.mean([j.get('peak_total_params', j.get('final_k', 1)*34186) for j in J_info[way]]):17.0f}" for way in ways))
        print(f"{'max_audit_dnll':26s}" + "".join(f"{np.max([j.get('max_audit_dnll', 0.0) for j in J_info[way]]):17.4f}" for way in ways))
        print(f"{'trunk_steps':26s}" + "".join(f"{np.mean([j.get('trunk_steps', 0) for j in J_info[way]]):17.1f}" for way in ways))
        print(f"{'final_k':26s}" + "".join(f"{np.mean([j.get('final_k', 1) for j in J_info[way]]):17.1f}" for way in ways))
        print(f"{'sec/life':26s}" + "".join(f"{np.mean([j.get('sec', 0) for j in J_info[way]]):17.1f}" for way in ways))

        for sw in shared_ways:
            ni = []
            for idx, lbl, thr in ((0, "whole", -1.0), (1, "back", -1.0), (3, "new", -2.0)):
                m, lb = one_sided_95_lower(V[sw][:, idx] - V["bank_v21"][:, idx])
                st = "NI_PASS" if lb >= thr else "NI_FAIL"
                ni.append(f"{lbl} {m:+5.2f} lb95={lb:+5.2f} {st}")
            print(f"  {sw:17s} - bank_v21 (95% 1s): " + " | ".join(ni))
            for rv in ("long", "recent_best", "together"):
                ps = []
                for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                    m, lo, hi = V17.ci99(V[sw][:, idx] - V[rv][:, idx])
                    tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                    ps.append(f"{lbl} {m:+5.2f}[{lo:+5.2f},{hi:+5.2f}]{tag}")
                print(f"  {sw:17s} - {rv:12s}: " + " | ".join(ps))
        ml, lo, hi = V17.ci99(V["shared_lora_r"][:, 0] - V["shared_lora_f"][:, 0])
        tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
        print(f"  shared_lora_r - shared_lora_f (whole): {ml:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")


def insects_race(workers, rehearse_tag="r2", coherent_flag=0):
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.RACE, w, s, rehearse_tag, coherent_flag) for w in INSECTS_RACE_WAYS for s in INSECTS_RACE_SEEDS]
        for line in ex.map(insects_v26_job, jobs):
            print(line, flush=True)
    insects_show()


def insects_show():
    ways = INSECTS_RACE_WAYS
    y = np.unique(np.loadtxt(I.DATA / f"{I.RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(insects_file(I.RACE, w, s))["right"] for s in INSECTS_RACE_SEEDS]) * 100.0 for w in ways}
    S_sec = {w: round(float(np.mean([float(np.load(insects_file(I.RACE, w, s))["sec"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    K_cnt = {w: round(float(np.mean([int(np.load(insects_file(I.RACE, w, s))["final_k"]) for s in INSECTS_RACE_SEEDS])), 1) for w in ways}
    DN = {w: round(float(np.max([float(np.load(insects_file(I.RACE, w, s))["max_audit_dnll"]) for s in INSECTS_RACE_SEEDS])), 4) for w in ways}
    CP = {w: round(float(np.mean([float(np.load(insects_file(I.RACE, w, s))["ctx_pct"]) for s in INSECTS_RACE_SEEDS])), 2) for w in ways}
    print("\nMean sec/life:", S_sec, "| final_k:", K_cnt)
    print("ctx_pct%:", CP, "| max_audit_dnll:", DN)
    at = np.arange(n)
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>17s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():17.2f}" for w in ways))
        for sw in ("shared_compact_f", "shared_compact_r", "shared_lora_f"):
            nis = []
            for k in ("whole", "known"):
                m = parts[k]
                mean_d, lb95 = one_sided_95_lower((V[sw] - V["bank_v21"])[:, m].mean(1))
                nis.append(f"{k} {mean_d:+.2f} lb95={lb95:+.2f} {'NI_PASS' if lb95 >= -1.0 else 'NI_FAIL'}")
            print(f"  {sw:17s} - bank_v21 (95% 1s): " + " | ".join(nis))
            for rv in ("plain", "long", "recent"):
                out = []
                for k in ("whole", "new", "known"):
                    m = parts[k]
                    D = V[sw] - V[rv]
                    m1, a1, b1 = V17.ci99(D[:, m].mean(1), 0)
                    blk = at // I.BLOCK
                    blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                    _, a2, b2 = V17.ci99(blocks, 1)
                    word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                    out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
                print(f"  {sw:17s} - {rv:7s}: " + " | ".join(out))


def gradcheck():
    rng = np.random.default_rng(42)
    x = rng.standard_normal((5, 20))
    y = rng.integers(0, 10, 5)
    w = rng.uniform(0.1, 1.0, 5)
    w /= w.sum()
    for arch in ("compact", "film", "lora"):
        trunk = SharedTrunk(np.random.default_rng(1), 20, 16, 10, include_head=(arch == "compact"))
        if arch == "compact":
            ctx = CompactContext(trunk, np.random.default_rng(2), 20, 16, 10, head_rank=4)
            ctx.P[3][:] = rng.standard_normal(ctx.P[3].shape) * 0.05  # nonzero Qh
        elif arch == "film":
            ctx = FiLMHeadContext(trunk, np.random.default_rng(2), 20, 16, 10)
        else:
            ctx = LoRAFiLMContext(trunk, np.random.default_rng(2), 20, 16, 10, rank=8)
            ctx.P[1][:] = rng.standard_normal(ctx.P[1].shape) * 0.05  # nonzero B
        ctx.P[0][:] = rng.standard_normal(ctx.P[0].shape) * 0.1
        ctx.P[1][:] = rng.standard_normal(ctx.P[1].shape) * 0.1
        anchor_P = [rng.standard_normal(p.shape) * 0.05 for p in ctx.P]
        c_grads, t_grads = ctx.grads(x, y, w, train_trunk=True, wd_adapter=0.02, wd_head=0.03, anchor_P=anchor_P)

        def loss_fn():
            p = ctx.probs(x)
            ce = float(-np.sum(w * np.log(np.maximum(p[np.arange(len(y)), y], 1e-30))))
            reg = 0.0
            for idx, (p_cur, p_anc) in enumerate(zip(ctx.P, anchor_P)):
                wd = 0.02 if idx < ctx.ADAPTER_COUNT else 0.03
                reg += 0.5 * wd * float(np.sum((p_cur - p_anc) ** 2))
            return ce + reg

        max_err = 0.0
        eps = 1e-5
        for arr_list, grad_list in ((ctx.P, c_grads), (trunk.P, t_grads)):
            for arr, grad in zip(arr_list, grad_list):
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
                    denom = max(abs(num) + abs(ana), 1e-6)
                    err = abs(num - ana) / denom
                    if err > max_err:
                        max_err = err
                    it.iternext()
        print(f"gradcheck {arch:8s}: max_rel_err={max_err:.3e}")
        assert max_err < 1e-5, f"gradcheck failed for {arch}: {max_err}"
    print("GRADCHECK PASS")


def selftest():
    gradcheck()

    # PARAM_BUDGET_CHECK
    t_c = SharedTrunk(np.random.default_rng(1), 256, 128, 10, include_head=True)
    c_c = CompactContext(t_c, np.random.default_rng(2), 256, 128, 10)
    assert c_c.n_params() == 818 and abs(100 * 818 / full_net_param_count(256) - 2.39) < 0.02
    assert abs(100 * 818 / full_net_param_count(33) - 14.50) < 0.02
    c_f = FiLMHeadContext(SharedTrunk(np.random.default_rng(1), 256, 128, 10), np.random.default_rng(2), 256, 128, 10)
    assert c_f.n_params() == 1546
    c_l = LoRAFiLMContext(SharedTrunk(np.random.default_rng(1), 256, 128, 10), np.random.default_rng(2), 256, 128, 10, rank=8)
    assert c_l.n_params() == 4618 and 100 * 4618 / full_net_param_count(256) < 15.0
    print("PARAM_BUDGET_CHECK PASS")

    rng = np.random.default_rng(42)
    for arch in ("compact", "lora"):
        lrn = SharedBankLearner(arch, np.random.default_rng(7), np.random.default_rng(8), 20, 10, rehearse=False)
        for _ in range(130):
            lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
        c1 = lrn.bank[0].clone(fresh_adam=False, buf=B19.make_ctx_buffer("res1000", 20, np.float32, lrn.buf_rng))
        lrn.bank.append(c1)
        lrn.trunk_frozen = True
        lrn.occ = np.append(lrn.occ, 1.0)
        lrn.age.append(0)
        lrn.pi_route = np.array([0.05, 0.90, 0.05])

        snap_trunk = [p.copy() for p in lrn.trunk.P]
        snap_c0 = [p.copy() for p in lrn.bank[0].P]
        snap_m0 = [m.copy() for m in lrn.bank[0].M]
        x_probe = rng.standard_normal((8, 20)).astype(np.float32)
        p_probe0 = lrn.bank[0].probs(x_probe).copy()

        trig_before = lrn.fast_triggers
        for _ in range(10):
            lrn.steady_ll_slow = 0.0
            lrn.steady_ll_fast = -5.0
            lrn.pi_route = np.array([0.02, 0.96, 0.02])
            lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
        assert lrn.fast_triggers == trig_before

        lrn._trigger_fast_scout(lrn.bank[1])
        for _ in range(4):
            lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
            assert not lrn._fast_ready()

        for a, b in zip(snap_trunk, lrn.trunk.P):
            assert np.array_equal(a, b)
        for a, b in zip(snap_c0, lrn.bank[0].P):
            assert np.array_equal(a, b)
        for a, b in zip(snap_m0, lrn.bank[0].M):
            assert np.array_equal(a, b)
        assert np.array_equal(p_probe0, lrn.bank[0].probs(x_probe))
    print("ZERO_TRUNK_DRIFT & REVERSIBLE_EXACT_RESTORE PASS")

    # REHEARSED_CONSOLIDATION_CHECK
    for arch in ("compact", "lora"):
        lrn_r = SharedBankLearner(arch, np.random.default_rng(7), np.random.default_rng(8), 20, 10, rehearse=True, rehearse_every=16, lr_trunk=1e-4, lr_align=2e-4)
        for _ in range(150):
            lrn_r.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
        c1 = lrn_r.bank[0].clone(fresh_adam=False, buf=B19.make_ctx_buffer("res1000", 20, np.float32, lrn_r.buf_rng))
        c1.buf.add_batch(rng.standard_normal((40, 20)).astype(np.float32), rng.integers(0, 10, 40))
        lrn_r.bank[0].audit_buf.add_batch(rng.standard_normal((16, 20)).astype(np.float32), rng.integers(0, 10, 16))
        lrn_r.bank.append(c1)
        lrn_r.trunk_frozen = True
        lrn_r.occ = np.append(lrn_r.occ, 1.0)
        lrn_r.age.append(0)
        lrn_r.pi_route = np.array([0.05, 0.90, 0.05])
        for _ in range(40):
            lrn_r.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
        assert lrn_r.trunk_steps >= 1
        assert np.isfinite(lrn_r.max_audit_dnll)
    print("REHEARSED_CONSOLIDATION_CHECK PASS")
    print("SELFTEST ALL PASS")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "practice_all":
        practice_all(int(sys.argv[2]))
    elif cmd == "race":
        rt = sys.argv[3] if len(sys.argv) > 3 else "r2"
        cf = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        cifar_race(int(sys.argv[2]), rehearse_tag=rt, coherent_flag=cf)
    elif cmd == "show":
        cifar_show()
    elif cmd == "insects_race":
        rt = sys.argv[3] if len(sys.argv) > 3 else "r2"
        cf = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        insects_race(int(sys.argv[2]), rehearse_tag=rt, coherent_flag=cf)
    elif cmd == "insects_show":
        insects_show()
    else:
        raise ValueError(cmd)
