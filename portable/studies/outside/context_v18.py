"""Bayesian Soft-Switching Context Bank and Fast Scout (design/memory_outside_v18.md).
  python context_v18.py gradcheck
  EYES= | self | blind python context_v18.py practice 4
  python context_v18.py insects_practice 4
  EYES= | self | blind python context_v18.py race 4 <eps> <delta> <ways_csv>
  EYES= | self | blind python context_v18.py show <ways_csv>
  python context_v18.py insects_race 4 <eps> <delta> <scout_win> <ways_csv>
  python context_v18.py insects_show <ways_csv>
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
from ask import Net  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v18"
INSECTS_OUT = Path(__file__).resolve().parents[2] / "output" / "outside_v18_insects"
WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, OLD, LOOK = R.NEW, R.OLD, R.LOOK
PRACTICE_SEEDS = range(920, 924)
RACE_SEEDS = range(600, 608)
INSECTS_RACE_SEEDS = range(1400, 1408)
NAMES = V17.NAMES


def eyes_tag():
    return calm.HOME.name


def cifar_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}.json"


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


class FullNetContext:
    def __init__(self, net, wide, buf_cap=200, dtype=np.float32):
        self.net = net
        self.wide = wide
        self.dtype = dtype
        self.buf = RingBuffer(buf_cap, wide, dtype)

    def probs(self, x):
        W, b, U, c = self.net.P
        h = np.maximum(x @ W + b, 0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def learn(self, x, y, w, train_trunk=True):
        self.net.learn(x, y, w)

    def clone(self, fresh_adam=True, buf_cap=None):
        new_net = deepcopy(self.net)
        if fresh_adam:
            new_net.M = [np.zeros_like(p) for p in new_net.P]
            new_net.V = [np.zeros_like(p) for p in new_net.P]
            new_net.t = 0
        return FullNetContext(new_net, self.wide, buf_cap or self.buf.cap, self.dtype)


class SharedTrunk:
    def __init__(self, rng, d_in, d_hid=128, lr=1e-3):
        self.P = [
            rng.standard_normal((d_in, d_hid)) * np.sqrt(2 / d_in),
            np.zeros(d_hid),
        ]
        self.M = [np.zeros_like(p) for p in self.P]
        self.V = [np.zeros_like(p) for p in self.P]
        self.t = 0
        self.lr = lr

    def step_adam(self, grads):
        self.t += 1
        for i, g in enumerate(grads):
            self.M[i] += 0.1 * (g - self.M[i])
            self.V[i] += 0.001 * (g * g - self.V[i])
            self.P[i] -= self.lr * (self.M[i] / (1 - 0.9 ** self.t)) / (np.sqrt(self.V[i] / (1 - 0.999 ** self.t)) + 1e-8)


class LoRAContext:
    def __init__(self, trunk, rng, d_in, d_hid=128, n_out=10, rank=8, lr=1e-3, buf_cap=200, dtype=np.float32):
        self.trunk = trunk
        self.d_in, self.d_hid, self.n_out, self.rank, self.lr = d_in, d_hid, n_out, rank, lr
        self.dtype = dtype
        self.buf = RingBuffer(buf_cap, d_in, dtype)
        if rank > 0:
            self.P = [
                rng.standard_normal((d_in, rank)) * 0.01,
                np.zeros((rank, d_hid)),
                np.zeros(d_hid),
                rng.standard_normal((d_hid, n_out)) * np.sqrt(1 / d_hid),
                np.zeros(n_out),
            ]
        else:
            self.P = [
                np.zeros(d_hid),
                rng.standard_normal((d_hid, n_out)) * np.sqrt(1 / d_hid),
                np.zeros(n_out),
            ]
        self.M = [np.zeros_like(p) for p in self.P]
        self.V = [np.zeros_like(p) for p in self.P]
        self.t = 0

    def probs(self, x):
        W, b = self.trunk.P
        if self.rank > 0:
            A, B, db, U, c = self.P
            z = x @ W + b + db + (x @ A) @ B
        else:
            db, U, c = self.P
            z = x @ W + b + db
        h = np.maximum(z, 0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        return p / p.sum(1, keepdims=True)

    def grads(self, x, y, w, train_trunk=True):
        W, b = self.trunk.P
        if self.rank > 0:
            A, B, db, U, c = self.P
            r = x @ A
            z = x @ W + b + db + r @ B
        else:
            db, U, c = self.P
            z = x @ W + b + db
        h = np.maximum(z, 0)
        s = h @ U + c
        s = s - s.max(1, keepdims=True)
        p = np.exp(s)
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1
        p *= w[:, None]
        g_U = h.T @ p
        g_c = p.sum(0)
        dh = (p @ U.T) * (h > 0)
        g_db = dh.sum(0)
        if self.rank > 0:
            g_B = r.T @ dh
            g_A = x.T @ (dh @ B.T)
            c_grads = [g_A, g_B, g_db, g_U, g_c]
        else:
            c_grads = [g_db, g_U, g_c]
        t_grads = [x.T @ dh, dh.sum(0)] if train_trunk else None
        return c_grads, t_grads

    def learn(self, x, y, w, train_trunk=True):
        c_grads, t_grads = self.grads(x, y, w, train_trunk=train_trunk)
        self.t += 1
        for i, g in enumerate(c_grads):
            self.M[i] += 0.1 * (g - self.M[i])
            self.V[i] += 0.001 * (g * g - self.V[i])
            self.P[i] -= self.lr * (self.M[i] / (1 - 0.9 ** self.t)) / (np.sqrt(self.V[i] / (1 - 0.999 ** self.t)) + 1e-8)
        if train_trunk:
            self.trunk.step_adam(t_grads)

    def clone(self, fresh_adam=True, buf_cap=None):
        obj = LoRAContext.__new__(LoRAContext)
        obj.trunk = self.trunk  # share trunk reference
        obj.d_in, obj.d_hid, obj.n_out, obj.rank, obj.lr = self.d_in, self.d_hid, self.n_out, self.rank, self.lr
        obj.dtype = self.dtype
        obj.buf = RingBuffer(buf_cap or self.buf.cap, self.d_in, self.dtype)
        obj.P = [p.copy() for p in self.P]
        if fresh_adam:
            obj.M = [np.zeros_like(p) for p in obj.P]
            obj.V = [np.zeros_like(p) for p in obj.P]
            obj.t = 0
        else:
            obj.M = [m.copy() for m in self.M]
            obj.V = [v.copy() for v in self.V]
            obj.t = self.t
        return obj


class BayesianContextLearner:
    """Sticky-HMM Bayesian Context Bank + Permanent Fast Scout."""
    K_MAX = 7
    CTX_BUF = 200
    WIN_STEPS = 50
    N_CONSEC = 2
    MIN_OCC_AGE = 500
    DELAY = 10

    def __init__(self, arch, start_rng, relive_rng, d_in, n_classes, eps=0.01, delta=0.10, scout_win=20, dtype=np.float32, chance_classes=None):
        self.arch = arch
        self.relive = relive_rng
        self.d_in = d_in
        self.n_classes = n_classes
        self.chance_classes = chance_classes or n_classes
        self.eps = eps
        self.delta = delta
        self.scout_win = scout_win
        self.dtype = dtype

        if arch == "bank":
            c0 = FullNetContext(Net(start_rng, (d_in, 128, n_classes)), d_in, self.CTX_BUF, dtype)
        elif arch == "lora":
            trunk = SharedTrunk(start_rng, d_in, 128)
            c0 = LoRAContext(trunk, start_rng, d_in, 128, n_classes, rank=8, buf_cap=self.CTX_BUF, dtype=dtype)
        elif arch == "heads":
            trunk = SharedTrunk(start_rng, d_in, 128)
            c0 = LoRAContext(trunk, start_rng, d_in, 128, n_classes, rank=0, buf_cap=self.CTX_BUF, dtype=dtype)
        else:
            raise ValueError(arch)

        self.bank = [c0]
        self.scout = None
        self.pi = np.array([1.0], dtype=float)
        self.occ = np.array([1.0], dtype=float)
        self.age = [0]
        self.seen = 0
        self.t = 0
        self.last_200 = RingBuffer(self.CTX_BUF, d_in, dtype)
        self.stage = deque()
        self.ema_adv = 0.0
        self.reanchor_streak = 0
        self.win_advs = []
        self.win_lls = []
        self.win_streak = 0
        self.promotions = []

    def probs(self, x):
        if self.scout is None:
            return self.bank[0].probs(x)
        out = np.zeros((len(x), self.n_classes), dtype=float)
        for k, ctx in enumerate(self.bank):
            out += self.pi[k] * ctx.probs(x)
        out += self.pi[-1] * self.scout.probs(x)
        return out

    def says(self, x):
        return self.probs(x).argmax(1)

    def _train_ctx(self, ctx, x1, y1, min_buf, train_trunk):
        if ctx.buf.n >= min_buf:
            bx, by = ctx.buf.sample(self.relive, OLD)
            x = np.vstack([x1, bx])
            y = np.append(y1, by)
            w = np.append(np.full(len(y1), 0.5 / len(y1)), np.full(OLD, 0.5 / OLD))
        else:
            x, y, w = x1, y1, np.full(len(y1), 1.0 / len(y1))
        ctx.learn(x, y, w, train_trunk=train_trunk)

    def step(self, x1, y1):
        """Strictly causal: score BEFORE updating, then update and route."""
        self.last_200.add_batch(x1, y1)
        if self.scout is None:
            self.bank[0].buf.add_batch(x1, y1)
            self._train_ctx(self.bank[0], x1, y1, min_buf=32, train_trunk=True)
            self.age[0] += 1
            self.seen += len(y1)
            self.t += 1
            if self.seen >= 200:
                self.scout = self.bank[0].clone(fresh_adam=True, buf_cap=self.scout_win)
                self.pi = np.array([1.0 - self.eps, self.eps], dtype=float)
            return

        K = len(self.bank)
        P_list = [ctx.probs(x1) for ctx in self.bank] + [self.scout.probs(x1)]
        idx_y = np.arange(len(y1))
        ll = np.array([np.log(np.maximum(P_k[idx_y, y1], 0.01)).sum() for P_k in P_list], dtype=float)

        # Bank-only mixture log-likelihood for promotion test
        pi_bank = self.pi[:K]
        pi_bank_norm = pi_bank / max(pi_bank.sum(), 1e-12)
        P_bank_mix = np.zeros_like(P_list[0])
        for k in range(K):
            P_bank_mix += pi_bank_norm[k] * P_list[k]
        ll_bank_mix = float(np.log(np.maximum(P_bank_mix[idx_y, y1], 0.01)).sum())
        ll_scout = float(ll[-1])

        # Sticky-HMM Bayesian update
        prior = (1.0 - self.eps) * self.pi + self.eps / len(self.pi)
        log_post = np.log(np.maximum(prior, 1e-12)) + ll
        log_post -= log_post.max()
        self.pi = np.exp(log_post)
        self.pi /= self.pi.sum()

        self.occ = 0.9995 * self.occ + self.pi[:K]
        for k in range(K):
            self.age[k] += 1

        k_star = int(np.argmax(self.pi[:K]))
        train_trunk = (K == 1)

        if self.pi[k_star] >= 0.50:
            self._train_ctx(self.bank[k_star], x1, y1, min_buf=32, train_trunk=train_trunk)

        # 10-step delayed staging queue for stored context buffers
        self.stage.append((self.t, x1, y1, k_star))
        if self.stage[0][0] <= self.t - self.DELAY:
            _, x_old, y_old, k_old = self.stage.popleft()
            if k_old < K and k_star == k_old and self.pi[k_star] >= 0.80:
                self.bank[k_old].buf.add_batch(x_old, y_old)

        # Permanent scout always adapts on current stream
        self.scout.buf.add_batch(x1, y1)
        self._train_ctx(self.scout, x1, y1, min_buf=2, train_trunk=False)

        adv_step = (ll_scout - ll_bank_mix) / len(y1)
        scout_ll_step = ll_scout / len(y1)
        self.ema_adv = 0.95 * self.ema_adv + 0.05 * adv_step

        if self.pi[k_star] > 0.90 and self.ema_adv < 0.0:
            self.reanchor_streak += 1
        else:
            self.reanchor_streak = 0

        if self.reanchor_streak >= 50:
            old_buf = self.scout.buf
            self.scout = self.bank[k_star].clone(fresh_adam=True, buf_cap=self.scout_win)
            self.scout.buf = old_buf
            self.reanchor_streak = 0
            self.win_streak = 0
            self.win_advs.clear()
            self.win_lls.clear()
            if self.pi[-1] > self.eps:
                diff = self.pi[-1] - self.eps
                self.pi[-1] = self.eps
                self.pi[:K] += diff * (self.pi[:K] / max(self.pi[:K].sum(), 1e-12))

        self.win_advs.append(adv_step)
        self.win_lls.append(scout_ll_step)
        if len(self.win_advs) >= self.WIN_STEPS:
            mean_adv = float(np.mean(self.win_advs))
            mean_ll = float(np.mean(self.win_lls))
            self.win_advs.clear()
            self.win_lls.clear()
            chance_floor = -np.log(self.chance_classes) + 0.20
            if mean_adv >= self.delta and mean_ll > chance_floor:
                self.win_streak += 1
            else:
                self.win_streak = 0

            if self.win_streak >= self.N_CONSEC:
                self.win_streak = 0
                self._promote(k_star)

        self.seen += len(y1)
        self.t += 1

    def _promote(self, k_star):
        K = len(self.bank)
        evict_idx = None
        if K >= self.K_MAX:
            eligible = [k for k in range(K) if self.age[k] >= self.MIN_OCC_AGE]
            if not eligible:
                return
            evict_idx = min(eligible, key=lambda k: self.occ[k])

        new_ctx = self.scout.clone(fresh_adam=False, buf_cap=self.CTX_BUF)
        # Seed new context's ring buffer with last 200 stream moments
        n_seed = self.last_200.n
        new_ctx.buf.x[:n_seed] = self.last_200.x[:n_seed]
        new_ctx.buf.y[:n_seed] = self.last_200.y[:n_seed]
        new_ctx.buf.n = n_seed
        new_ctx.buf.pos = self.last_200.pos % self.CTX_BUF

        scout_mass = float(self.pi[-1])
        if evict_idx is not None:
            self.bank[evict_idx] = new_ctx
            self.occ[evict_idx] = 1.0
            self.age[evict_idx] = 0
            self.pi[evict_idx] = max(scout_mass, 0.50)
            self.pi[-1] = self.eps
            self.pi /= self.pi.sum()
        else:
            self.bank.append(new_ctx)
            self.occ = np.append(self.occ, 1.0)
            self.age.append(0)
            new_pi = np.zeros(len(self.bank) + 1, dtype=float)
            new_pi[:K] = self.pi[:K]
            new_pi[K] = max(scout_mass, 0.50)
            new_pi[-1] = self.eps
            new_pi /= new_pi.sum()
            self.pi = new_pi

        # Re-anchor scout fresh
        old_buf = self.scout.buf
        self.scout = new_ctx.clone(fresh_adam=True, buf_cap=self.scout_win)
        self.scout.buf = old_buf
        self.reanchor_streak = 0
        self.promotions.append(self.t)


def gradcheck():
    rng = np.random.default_rng(42)
    x = rng.standard_normal((6, 20))
    y = rng.integers(0, 10, 6)
    w = rng.uniform(0.1, 1.0, 6)
    w /= w.sum()
    for rank in (8, 0):
        trunk = SharedTrunk(np.random.default_rng(1), 20, 16)
        ctx = LoRAContext(trunk, np.random.default_rng(2), 20, 16, 10, rank=rank)
        if rank > 0:
            ctx.P[1][:] = rng.standard_normal(ctx.P[1].shape) * 0.05
        c_grads, t_grads = ctx.grads(x, y, w, train_trunk=True)

        def loss_fn():
            p = ctx.probs(x)
            return float(-np.sum(w * np.log(np.maximum(p[np.arange(len(y)), y], 1e-30))))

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
        print(f"gradcheck rank={rank}: max_rel_err={max_err:.3e}")
        assert max_err < 1e-5, f"gradcheck failed: {max_err}"
    print("GRADCHECK PASS")


def cifar_v18_life(world, arch, seed, eps=0.01, delta=0.10, scout_win=20):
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

    learner = BayesianContextLearner(arch, start, relive, X.shape[1], 10, eps=eps, delta=delta, scout_win=scout_win, dtype=X.dtype)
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
        final_k=len(learner.bank),
        sec=round(time.time() - t0, 2),
    )


def run_cifar_job(job):
    world, way, arch, seed, eps, delta, borrow_way = job
    p = cifar_file(world, way, seed)
    if p.exists():
        return job, round(json.loads(p.read_text()).get("sec", 0), 1)
    if arch in ("bank", "lora", "heads"):
        res = cifar_v18_life(world, arch, seed, eps=eps, delta=delta, scout_win=20)
    else:
        borrowed = None
        if borrow_way is not None:
            borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
        res = V17.cifar_life(world, arch, seed, margin=0.0, borrowed=borrowed)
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
    specs = [
        ("long", "long", 0.01, 0.10),
        ("swapfair", "swapfair", 0.01, 0.10),
        ("bank_p1", "bank", 0.01, 0.10),
        ("bank_p2", "bank", 0.02, 0.15),
        ("lora_p1", "lora", 0.01, 0.10),
        ("lora_p2", "lora", 0.02, 0.15),
        ("heads_p1", "heads", 0.01, 0.10),
    ]
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(w, way, arch, s, eps, delta, None) for s in PRACTICE_SEEDS for w in WORLDS for way, arch, eps, delta in specs]
        for j, sec in ex.map(run_cifar_job, jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[3]}  {sec:.1f} s", flush=True)
        rec_jobs = [(w, "recent_best", "recent_best", s, 0.01, 0.10, "long") for s in PRACTICE_SEEDS for w in WORLDS]
        for j, sec in ex.map(run_cifar_job, rec_jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[3]}  {sec:.1f} s", flush=True)

    ways = [sp[0] for sp in specs] + ["recent_best"]
    for w in WORLDS:
        print(f"\n{eyes_tag()} {w} v18 practice (4 lives):")
        print(f"{'way':14s} {'whole':>7s} {'back':>7s} {'new':>7s} {'prom/sgn':>9s} {'sec':>6s}")
        for way in ways:
            V = np.array([cifar_parts(w, way, s) for s in PRACTICE_SEEDS]).mean(0)
            J = [json.loads(cifar_file(w, way, s).read_text()) for s in PRACTICE_SEEDS]
            pr = np.mean([len(j.get("promotions", j.get("caught", []))) for j in J])
            sc = np.mean([j.get("sec", 0) for j in J])
            print(f"{way:14s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {pr:9.1f} {sc:6.1f}")


def insects_v18_job(job):
    stream_name, way, arch, seed, eps, delta, scout_win = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        return f"{stream_name[:6]} {way:12s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom {len(z['promotions'])}  {float(z['sec']):.1f} s"
    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    start, relive, drop = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
    right = np.zeros(len(X), bool)
    if arch in ("bank", "lora", "heads"):
        learner = BayesianContextLearner(arch, start, relive, 33, 10, eps=eps, delta=delta, scout_win=scout_win, dtype=np.float32, chance_classes=6)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            right[a:a + NEW] = learner.says(x1) == y1
            learner.step(x1, y1)
        proms = np.array(learner.promotions)
        final_k = len(learner.bank)
    else:
        brain = V17.CleanInsects(start, relive, drop, 33, len(X) + NEW, arch)
        for a in range(0, len(X) - NEW + 1, NEW):
            x1, y1 = X[a:a + NEW], y[a:a + NEW]
            right[a:a + NEW] = brain.says(x1) == y1
            brain.learn(x1, y1)
        proms = np.array(brain.caught)
        final_k = 1
    sec = round(time.time() - t0, 2)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p, right=right, promotions=proms, final_k=np.array(final_k), sec=np.array(sec))
    return f"{stream_name[:6]} {way:12s} {seed}  from_first {100 * right.mean():5.2f}  whole {100 * right[I.START:].mean():5.2f}  prom {len(proms)}  {sec:.1f} s"


def insects_practice(workers):
    jobs = [
        (I.PRACTICE, "long", "long", 1190, 0.01, 0.10, 20),
        (I.PRACTICE, "recent", "recent", 1190, 0.01, 0.10, 20),
        (I.PRACTICE, "bank_w100", "bank", 1190, 0.01, 0.10, 100),
        (I.PRACTICE, "bank_w400", "bank", 1190, 0.01, 0.10, 400),
        (I.PRACTICE, "lora_w100", "lora", 1190, 0.01, 0.10, 100),
        (I.PRACTICE, "lora_w400", "lora", 1190, 0.01, 0.10, 400),
        (I.PRACTICE, "heads_w400", "heads", 1190, 0.01, 0.10, 400),
    ]
    with ProcessPoolExecutor(workers) as ex:
        for line in ex.map(insects_v18_job, jobs):
            print(line, flush=True)


def cifar_race(workers, eps, delta, ways_csv):
    V17.ensure_seen(RACE_SEEDS, offset=600)
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    first = [w for w in ways if w != "recent_best"]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(w, way, way, s, eps, delta, None) for s in RACE_SEEDS for w in WORLDS for way in first]
        for j, sec in ex.map(run_cifar_job, jobs1):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[3]}  {sec:.1f} s", flush=True)
        if "recent_best" in ways:
            jobs2 = [(w, "recent_best", "recent_best", s, eps, delta, "long") for s in RACE_SEEDS for w in WORLDS]
            for j, sec in ex.map(run_cifar_job, jobs2):
                print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:14s} {j[3]}  {sec:.1f} s", flush=True)
    cifar_show(ways_csv)


def cifar_show(ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    cands = [w for w in ways if w in ("bank", "lora", "heads")]
    rivals = [w for w in ways if w not in cands]
    for w in WORLDS:
        V = {way: np.array([cifar_parts(w, way, s) for s in RACE_SEEDS]) for way in ways}
        print(f"\n{eyes_tag()}, {w}, 8 nets (seeds 600-607):")
        print(f"{'':38s}" + "".join(f"{way:>14s}" for way in ways))
        for i, name in enumerate(NAMES):
            print(f"{name:38s}" + "".join(f"{V[way][:, i].mean():14.2f}" for way in ways))
        J_info = {way: [json.loads(cifar_file(w, way, s).read_text()) for s in RACE_SEEDS] for way in ways}
        print(f"{'promotions/signs':38s}" + "".join(f"{np.mean([len(j.get('promotions', j.get('caught', []))) for j in J_info[way]]):14.1f}" for way in ways))
        print(f"{'sec/life':38s}" + "".join(f"{np.mean([j.get('sec', 0) for j in J_info[way]]):14.1f}" for way in ways))
        for cand in cands:
            for rv in rivals:
                parts_str = []
                for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                    m, lo, hi = V17.ci99(V[cand][:, idx] - V[rv][:, idx])
                    tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                    parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")
                print(f"  {cand} minus {rv:14s}: " + "  |  ".join(parts_str))
        if "lora" in ways and "bank" in ways:
            parts_str = []
            for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                m, lo, hi = V17.ci99(V["lora"][:, idx] - V["bank"][:, idx])
                parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]")
            print(f"  lora minus bank          : " + "  |  ".join(parts_str))


def insects_race(workers, eps, delta, scout_win, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.RACE, w, w, s, eps, delta, scout_win) for w in ways for s in INSECTS_RACE_SEEDS]
        for line in ex.map(insects_v18_job, jobs):
            print(line, flush=True)
    insects_show(ways_csv)


def insects_show(ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    y = np.unique(np.loadtxt(I.DATA / f"{I.RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(insects_file(I.RACE, w, s))["right"] for s in INSECTS_RACE_SEEDS]) * 100. for w in ways}
    S_sec = {w: np.mean([float(np.load(insects_file(I.RACE, w, s))["sec"]) for s in INSECTS_RACE_SEEDS]) for w in ways}
    P_cnt = {w: np.mean([len(np.load(insects_file(I.RACE, w, s))["promotions"]) for s in INSECTS_RACE_SEEDS]) for w in ways}
    print("\nMean sec/life:", {k: round(v, 1) for k, v in S_sec.items()}, "| mean prom/signs:", {k: round(v, 1) for k, v in P_cnt.items()})
    at = np.arange(n)
    cands = [w for w in ways if w in ("bank", "lora", "heads")]
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>12s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():12.2f}" for w in ways))
        for cand in cands:
            for b in [w for w in ("long", "plain", "recent") if w in ways]:
                out = []
                for k in ("whole", "new", "known"):
                    m = parts[k]
                    D = V[cand] - V[b]
                    nets = D[:, m].mean(1)
                    blk = at // I.BLOCK
                    blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                    m1, a1, b1 = V17.ci99(nets, 0)
                    _, a2, b2 = V17.ci99(blocks, 1)
                    word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                    out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
                print(f"  {cand} - {b:6s}: " + " | ".join(out))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "gradcheck":
        gradcheck()
    elif cmd == "practice":
        cifar_practice(int(sys.argv[2]))
    elif cmd == "insects_practice":
        insects_practice(int(sys.argv[2]))
    elif cmd == "race":
        cifar_race(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
    elif cmd == "show":
        cifar_show(sys.argv[2])
    elif cmd == "insects_race":
        insects_race(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif cmd == "insects_show":
        insects_show(sys.argv[2])
