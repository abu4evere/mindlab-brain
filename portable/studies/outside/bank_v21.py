"""Steady-LL-Triggered Sparse Dual-Speed Bayesian Context Bank (design/memory_outside_v21.md).
  python bank_v21.py selftest
  python bank_v21.py practice_all 4
  EYES= | self | blind python bank_v21.py race 4
  EYES= | self | blind python bank_v21.py show
  python bank_v21.py insects_race 4
  python bank_v21.py insects_show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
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
import calm  # noqa: E402
import clean_v17 as V17  # noqa: E402
import insects as I  # noqa: E402
import numpy as np  # noqa: E402
import rivals as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / "output" / "outside_v21"
INSECTS_OUT = ROOT / "output" / "outside_v21_insects"
V19_OUT = ROOT / "output" / "outside_v19"
V20_OUT = ROOT / "output" / "outside_v20"
V18_INSECTS = ROOT / "output" / "outside_v18_insects" / I.RACE

WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, LOOK = R.NEW, R.LOOK
PRACTICE_SEEDS = range(920, 924)
RACE_SEEDS = range(700, 708)
INSECTS_RACE_SEEDS = range(1400, 1408)
NAMES = V17.NAMES

CIFAR_RACE_WAYS = ("long", "recent_best", "together", "scouts_only_v21", "bank_v21")
INSECTS_RACE_WAYS = ("long", "plain", "recent", "recent_twice", "scouts_only_v21", "bank_v21")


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


class SteadyTriggerBankLearner(B20.SparseDualBankLearner):
    """SparseDualBankLearner with steady_scout LL sustained-surprise trigger + pi[k_star] < 0.85."""
    def __init__(self, way, start_rng, relive_rng, d_in, n_classes, eps=0.02, delta=0.15, scout_win=20, dtype=np.float32, chance_classes=None):
        mapped = "scouts_only_v20" if way == "scouts_only_v21" else "bank_v20"
        super().__init__(mapped, start_rng, relive_rng, d_in, n_classes, eps=eps, delta=delta, scout_win=scout_win, dtype=dtype, chance_classes=chance_classes)
        self.v21_way = way
        if self.k_max > 0:
            self.steady_ll_slow = None
            self.steady_ll_fast = None

    def step(self, x1, y1):
        if self.k_max == 0:
            super().step(x1, y1)
            return

        idx_y = np.arange(len(y1))
        P_mix = self.probs(x1)
        self.nll_sum += float(-np.log(np.maximum(P_mix[idx_y, y1], 0.01)).sum())

        self.last_200.add_batch(x1, y1)
        self.recent_clean.add_batch(x1, y1)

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

        # v21 trigger: steady_scout's own LL EMAs + pi_route[k_star] < 0.85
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
            elif self.fast_steps >= self.FAST_DEACT_STEPS and cooldown_ok and self.fast_surprise_streak >= self.SURPRISE_STREAK and self.pi_route[k_star] < 0.85:
                self._deactivate_fast_scout()
                self._trigger_fast_scout(self.bank[k_star])
        else:
            surprised = (self.steady_ll_slow - self.steady_ll_fast >= self.SURPRISE_THR) and (self.pi_route[k_star] < 0.85)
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


def cifar_v21_life(world, way, seed):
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

    learner = SteadyTriggerBankLearner(way, start, relive, X.shape[1], 10, eps=0.02, delta=0.15, scout_win=20, dtype=X.dtype)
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
    if way in ("bank_v21", "scouts_only_v21"):
        res = cifar_v21_life(world, way, seed)
    elif way == "together":
        sec = build_together_cifar_v21(world, seed)
        return job, sec
    else:
        borrowed = None
        if borrow_way is not None:
            borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
        orig_b19, orig_b20 = B19.OUT_BASE, B20.OUT_BASE
        B19.OUT_BASE = OUT_BASE
        B20.OUT_BASE = OUT_BASE
        try:
            res = B19.cifar_v17_with_probs(world, way, seed, borrowed=borrowed, save_probs=save_probs)
        finally:
            B19.OUT_BASE, B20.OUT_BASE = orig_b19, orig_b20
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def insects_v21_job(job):
    stream_name, way, seed = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        tr = int(z["fast_triggers"]) if "fast_triggers" in z else 0
        return f"{stream_name[:6]} {way:16s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  prom {len(z['promotions'])}  trig {tr}  k {int(z['final_k'])}  {float(z['sec']):.1f} s"

    if way not in ("bank_v21", "scouts_only_v21"):
        orig_ins = B20.INSECTS_OUT
        B20.INSECTS_OUT = INSECTS_OUT
        try:
            return B20.insects_v20_job((stream_name, way, seed, False))
        finally:
            B20.INSECTS_OUT = orig_ins

    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    right = np.zeros(len(X), bool)
    start, relive, _ = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
    learner = SteadyTriggerBankLearner(way, start, relive, 33, 10, eps=0.02, delta=0.15, scout_win=400, dtype=np.float32, chance_classes=6)
    for a in range(0, len(X) - NEW + 1, NEW):
        x1, y1 = X[a:a + NEW], y[a:a + NEW]
        p_pred = learner.probs(x1)
        right[a:a + NEW] = p_pred.argmax(1) == y1
        learner.step(x1, y1)
    proms = np.array(learner.promotions)
    sec = round(time.time() - t0, 2)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        p,
        right=right,
        promotions=proms,
        final_k=np.array(len(learner.bank)),
        grad_steps=np.array(learner.total_grad_steps),
        fast_triggers=np.array(learner.fast_triggers),
        preq_nll=np.array(round(learner.nll_sum / len(X), 5)),
        sec=np.array(sec),
    )
    return f"{stream_name[:6]} {way:16s} {seed}  from_first {100 * right.mean():5.2f}  whole {100 * right[I.START:].mean():5.2f}  prom {len(proms)}  trig {learner.fast_triggers}  k {len(learner.bank)}  {sec:.1f} s"


def practice_all(workers):
    gate_ok = True
    orig_home = calm.HOME
    out_root = orig_home.parent
    cifar_summary = {}
    for eye_name in ("", "self", "blind"):
        calm.HOME = out_root / ("outside_cifar" if eye_name == "" else f"outside_cifar_{eye_name}")
        V17.ensure_seen(PRACTICE_SEEDS, fixed=900)
        with ProcessPoolExecutor(workers) as ex:
            jobs = [(w, "bank_v21", s, False, None) for s in PRACTICE_SEEDS for w in WORLDS]
            for j, sec in ex.map(run_cifar_job, jobs):
                print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)

        eye_lbl = "named" if eye_name == "" else eye_name
        for w in WORLDS:
            print(f"\n{eyes_tag()} {w} v21 practice (4 lives):")
            print(f"{'way':16s} {'whole':>7s} {'back':>7s} {'new':>7s} {'b10_30':>7s} {'trig':>6s} {'prom':>6s} {'gs':>7s} {'sec':>6s}")
            rows = {}
            for way, base in (("long", V19_OUT), ("recent_best", V19_OUT), ("together", V19_OUT), ("scouts_only_v20", V20_OUT), ("bank_v21", OUT_BASE)):
                V = np.array([B20.cifar_parts_from_base(w, way, s, base) for s in PRACTICE_SEEDS]).mean(0)
                J = [json.loads(cifar_file(w, way, s, base=base).read_text()) for s in PRACTICE_SEEDS]
                tr = np.mean([j.get("fast_triggers", 0) for j in J])
                pr = np.mean([len(j.get("promotions", j.get("caught", []))) for j in J])
                gs = np.mean([j.get("grad_steps", 0) for j in J])
                sc = np.mean([j.get("sec", 0) for j in J])
                rows[way] = (V, tr, pr, gs, sc)
                print(f"{way:16s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {V[2]:7.2f} {tr:6.1f} {pr:6.1f} {gs:7.0f} {sc:6.1f}")
            cifar_summary[(eye_lbl, w)] = rows
            bv, lv = rows["bank_v21"][0], rows["long"][0]
            if bv[0] < lv[0] - 1.0 or bv[3] < lv[3] - 1.0:
                gate_ok = False

    calm.HOME = orig_home
    for w in WORLDS:
        bv, lv = cifar_summary[("named", w)]["bank_v21"][0], cifar_summary[("named", w)]["long"][0]
        if bv[3] - lv[3] < 2.0:
            gate_ok = False
    if cifar_summary[("named", "many")]["bank_v21"][0][1] - cifar_summary[("named", "many")]["long"][0][1] < 5.0:
        gate_ok = False

    print("\n=== INSECTS PRACTICE (abrupt_balanced, 1190) ===", flush=True)
    ins_res = {}
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.PRACTICE, w, 1190) for w in ("long", "recent", "bank_v21")]
        for line in ex.map(insects_v21_job, jobs):
            print(line, flush=True)
    for w in ("long", "recent", "bank_v21"):
        z = np.load(insects_file(I.PRACTICE, w, 1190))
        ins_res[w] = (100.0 * float(z["right"][I.START:].mean()), float(z["sec"]))
    speedup = ins_res["long"][1] / max(ins_res["bank_v21"][1], 1e-6)
    if ins_res["bank_v21"][0] <= ins_res["long"][0] or speedup < 4.0:
        gate_ok = False
    print(f"INSECTS abrupt_balanced: bank_v21={ins_res['bank_v21'][0]:.2f} ({ins_res['bank_v21'][1]:.1f}s) vs long={ins_res['long'][0]:.2f} ({ins_res['long'][1]:.1f}s) -> speedup={speedup:.2f}x", flush=True)
    print(f"GATE_PASS: {gate_ok}", flush=True)
    if not gate_ok:
        sys.exit(2)


def build_together_cifar_v21(world, seed, half=10):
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
                build_together_cifar_v21(w, s)
    cifar_show()


def cifar_show():
    ways = CIFAR_RACE_WAYS
    rivals = [w for w in ways if w != "bank_v21"]
    for w in WORLDS:
        V = {way: np.array([B20.cifar_parts_from_base(w, way, s, OUT_BASE) for s in RACE_SEEDS]) for way in ways}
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
                m, lo, hi = V17.ci99(V["bank_v21"][:, idx] - V[rv][:, idx])
                tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")
            print(f"  bank_v21 minus {rv:16s}: " + "  |  ".join(parts_str))


def insects_race(workers):
    ways_to_run = ("recent_twice", "scouts_only_v21", "bank_v21")
    with ProcessPoolExecutor(workers) as ex:
        jobs = [(I.RACE, w, s) for w in ways_to_run for s in INSECTS_RACE_SEEDS]
        for line in ex.map(insects_v21_job, jobs):
            print(line, flush=True)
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
    NLL, GS = {}, {}
    for w in ways:
        zs = [np.load(insects_file(I.RACE, w, s)) for s in INSECTS_RACE_SEEDS]
        NLL[w] = round(float(np.mean([float(z["preq_nll"]) if "preq_nll" in z else float("nan") for z in zs])), 4)
        GS[w] = int(np.mean([int(z["grad_steps"]) if "grad_steps" in z else -1 for z in zs]))
    print("\nMean sec/life:", S_sec, "| prom:", P_cnt, "| final_k:", K_cnt)
    print("Mean preq_nll:", NLL, "| grad_steps:", GS)
    at = np.arange(n)
    rivals = [w for w in ways if w != "bank_v21"]
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>16s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():16.2f}" for w in ways))
        for b in rivals:
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V["bank_v21"] - V[b]
                nets = D[:, m].mean(1)
                blk = at // I.BLOCK
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                m1, a1, b1 = V17.ci99(nets, 0)
                _, a2, b2 = V17.ci99(blocks, 1)
                word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
            print(f"  bank_v21 - {b:15s}: " + " | ".join(out))


def selftest():
    rng = np.random.default_rng(42)
    lrn = SteadyTriggerBankLearner("bank_v21", np.random.default_rng(7), np.random.default_rng(8), 20, 10, eps=0.02, delta=0.15, scout_win=20)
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

    # Return-skip check: when pi_route[k_star] >= 0.85, even a huge steady_ll drop must NOT trigger fast_scout
    trig_before = lrn.fast_triggers
    for _ in range(10):
        lrn.steady_ll_slow = 0.0
        lrn.steady_ll_fast = -5.0
        lrn.pi_route = np.array([0.02, 0.96, 0.02])
        lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
    assert lrn.fast_triggers == trig_before, "return_skip violated!"
    print("RETURN_SKIP_CHECK PASS")

    lrn._trigger_fast_scout(lrn.bank[1])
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

    trig_before = lrn.fast_triggers
    for _ in range(50):
        lrn.steady_ll_slow = 0.0
        lrn.steady_ll_fast = -5.0
        lrn.step(rng.standard_normal((2, 20)).astype(np.float32), rng.integers(0, 10, 2))
    assert lrn.fast_triggers == trig_before
    print("COOLDOWN_CHECK PASS")

    so = SteadyTriggerBankLearner("scouts_only_v21", np.random.default_rng(3), np.random.default_rng(4), 20, 10, eps=0.02, delta=0.15, scout_win=20)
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
