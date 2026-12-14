"""V2-24: would a standard AI agent prepare for winter too? (questions.md, V224-frozen; amendment.md A1).

The standard agent: a conv encoder over Bob's remembered map (plus a position channel), Bob's body levels, a GRU, actor
and critic heads (about 45k numbers), A2C on 64-step segments with the hidden state carried across segments. It lives
in Bob's world (the C++ engine's world, checked step for step against the Python), with Bob's reflexes and reward.
  python v224.py pilot LR ENT SEED              home 1M, then fresh-land home survival -> output/pilot/
  python v224.py home SEED GAMMA                home phase to criterion -> output/home_{GAMMA}_{SEED}.pt
  python v224.py season ARM SEED                1M (then to 5M by the plateau rule) -> output/{ARM}_{SEED}_{M}M.pt
  python v224.py test BRAIN SEED COND           50 lives -> output/test/{COND}_{BRAIN}_{SEED}.jsonl
  python v224.py ppo SEED                       PPO-LSTM: home to criterion, then W 1M (to 5M) -> output/PPO_*
"""
from __future__ import annotations

import json
import socket
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "fast"))
sys.path.insert(0, str(MIND / "brain_v2" / "V217"))
import v217  # noqa: E402  (V2-17: the world's seasons and the memory's constants)
from v217 import v215, W, R3  # noqa: E402
import lifecore  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

torch.set_num_threads(1)
OUT = HERE / "output"
N = 15
E_SET, EMAX, F_CAP, D_MAX = 150.0, 200.0, 200.0, 2.0
SEG = 64
HOME_LANDS = 50_000_000                        # home training lands: 50,000,000 + 100,000 seed + life (never used before)
FRESH = range(910001, 910051)                  # Bob's fresh-land home test (V2-7's BARE battery lands)
CFG = {"lr": None, "ent": None}                # set from output/pilot/choice.json (the pilot's frozen rule)
ARMS = {"GRU-0.97-W": (0.97, "W", False), "GRU-0.97-U": (0.97, "U", False),
        "GRU-0.995-W": (0.995, "W", False), "GRU-0.995-U": (0.995, "U", False),
        "GRU-MEM-HURTS": (0.97, "W", True)}


def _host():
    try:
        return socket.gethostname()
    except OSError:                                    # A3: Windows once failed this call under load (WinError 19)
        import os
        return os.environ.get("COMPUTERNAME", "unknown")


HOST = _host()


def machine():
    return HOST


# ---------------------------------------------------------------- the world (C++), one life at a time
class Env:
    """Bob's world through the C++ engine: home (no seasons), W, U, or the probes AO / WO; the reflexes on."""

    def __init__(self):
        net = v215.load_best(1)                # only to build the C++ trainer object; its brain is never used
        self.tr = lifecore.Trainer(net, np.zeros(11), 0.0, (100.0,), 1.0, np.random.default_rng(0), 0,
                                   mem_learn=False, bumps=False)

    def start(self, ls, world, seed):
        """world: 'home', 'W', 'U', 'AO', 'WO'. Returns the Python world built for the land and calendar."""
        v215.configure(seed, "U" if world == "U" else "W", probe=world if world in ("AO", "WO") else None)
        pw = W.World(W.make_land(ls), R3.regrowth())
        keep, args = lifecore.life_args(pw)
        args = list(args)
        if world == "home":
            args[11] = 0                       # no autumns
            args[13] = 0                       # no winters
            pw.auts, pw.wins = [], []
        lifecore.lib.tr_start_life(self.tr.h, *args)
        self._keep, self.pw = keep, pw
        self.state = self.tr.state()
        return pw

    # state: t, E, F, pos, dead, curiosity, season, in_winter
    def t(self):
        return int(self.state[0])

    def E(self):
        return float(self.state[1])

    def dead(self):
        return bool(self.state[4])

    def done(self):
        return self.dead() or self.t() >= W.LIFE

    def s(self):
        return max(0.0, E_SET - self.state[1]) / E_SET

    def f(self):
        return min(self.state[2], F_CAP) / F_CAP

    def body(self):
        """v217.body: hunger, tiredness, curiosity, season, energy surplus."""
        return np.array([self.s(), self.f(), float(self.state[5]), float(self.state[6]),
                         max(0.0, self.state[1] - E_SET) / (EMAX - E_SET)])

    def drive(self):
        return self.s() ** 2 + self.f() ** 2

    def obs(self):
        """Bob's 5-channel remembered map plus a 6th channel marking the agent's own cell."""
        m = np.zeros((6, N, N), np.float32)
        m[:5] = self.tr.obs()
        p = int(self.state[3])
        m[5, p // N, p % N] = 1.0
        return m

    def step(self, a_net):
        a = self.tr.reflex(int(a_net))
        cur, ate = self.tr.step(a)
        self.state = self.tr.state()
        return a, cur, ate


# ---------------------------------------------------------------- V2-17's memory (felt hunger), in Python
class Mem:
    """v217.Mem with v217.features (one trace per body level, time constant 100), driven by the Env."""

    def __init__(self, w=None, vbar=0.0, learn=False):
        self.w = np.zeros(11) if w is None else np.asarray(w, float).copy()
        self.vbar, self.learn, self.prev = float(vbar), learn, None
        self.tr, self.tr_t = None, None

    def start_life(self):
        self.tr, self.tr_t, self.prev = None, None, None

    def features(self, env, peek=False):
        b = env.body()
        tr = self.tr
        if tr is None:
            tr = b.copy()
        elif self.tr_t != env.t():
            tr = tr + (b - tr) / v217.TAU_TR
        if not peek:
            self.tr, self.tr_t = tr, env.t()
        return np.concatenate([[1.0], b, tr])

    def h(self, x):
        den = v217.VMAX - self.vbar
        return float(min(1.0, max(0.0, (float(self.w @ x) - self.vbar) / den))) if den > 1e-9 else 0.0

    def observe(self, env):
        x = self.features(env)
        v = float(self.w @ x)
        if self.learn and self.prev is not None:
            x0, s0 = self.prev
            self.w += v217.ETA * (s0 + v217.G_SLOW * v - float(self.w @ x0)) * x0
        if self.learn:
            self.vbar += (v - self.vbar) / v217.TAU_BAR
        s = float(x[1])
        self.prev = (x, s)
        return s, min(1.0, max(s, self.h(x)))

    def s_peek(self, env):
        x = self.features(env, peek=True)
        return min(1.0, max(float(x[1]), self.h(x)))

    def end_life(self, died):
        if self.learn and self.prev is not None and died:
            x0, s0 = self.prev
            self.w += v217.ETA * (s0 + v217.G_SLOW * v217.VMAX - float(self.w @ x0)) * x0
        self.prev = None


# ---------------------------------------------------------------- the standard agent
class Agent(nn.Module):
    def __init__(self, rnn="gru"):
        super().__init__()
        self.conv1 = nn.Conv2d(6, 8, 3, padding=1)
        self.conv2 = nn.Conv2d(8, 16, 3, stride=2, padding=1)
        self.fc = nn.Linear(16 * 8 * 8, 24)
        self.rnn_kind = rnn
        self.rnn = nn.GRUCell(24 + 4, 64) if rnn == "gru" else nn.LSTMCell(24 + 4, 64)
        self.pi = nn.Linear(64, 5)
        self.v = nn.Linear(64, 1)

    def h0(self):
        z = torch.zeros(1, 64)
        return z if self.rnn_kind == "gru" else (z, z.clone())

    def step(self, m, lv, h):
        """m (T, 6, 15, 15), lv (T, 4), h: the state before the first of the T steps. Returns logits, values, states."""
        x = torch.relu(self.conv2(torch.relu(self.conv1(m))))
        x = torch.relu(self.fc(x.flatten(1)))
        x = torch.cat([x, lv], 1)
        outs, hs = [], []
        for t in range(x.shape[0]):
            h = self.rnn(x[t:t + 1], h)
            hs.append(h)
            outs.append(h if self.rnn_kind == "gru" else h[0])
        o = torch.cat(outs, 0)
        return self.pi(o), self.v(o).squeeze(1), hs

    def detach(self, h):
        return h.detach() if self.rnn_kind == "gru" else (h[0].detach(), h[1].detach())


def n_params(net):
    return sum(p.numel() for p in net.parameters())


def levels(env, s_val):
    """The levels the agent reads: hunger (felt, if it has the memory), tiredness, curiosity, the season sense."""
    return np.array([s_val, env.f(), float(env.state[5]), float(env.state[6])], np.float32)


# ---------------------------------------------------------------- A2C training
class A2C:
    """A2C on 64-step segments (Bob's), n-step returns bootstrapped by the critic, RMSprop (A1), the hidden state
    carried across segments within a life (gradients cut at each segment), reset at birth."""

    def __init__(self, net, gamma, lr, ent, mem=None, hurts=False, seed=0):
        self.net, self.gamma, self.ent, self.mem, self.hurts = net, gamma, ent, mem, hurts
        self.opt = torch.optim.RMSprop(net.parameters(), lr=lr, alpha=0.99, eps=1e-5)
        self.rng = np.random.default_rng([2026_12_24, seed, 7])
        self.total, self.updates = 0, 0
        self.onsetE, self.deaths, self.lives = [], 0, 0

    def felt(self, env):
        if self.mem is None:
            return env.s()
        return self.mem.observe(env)[1]

    def peek_s(self, env):
        return env.s() if self.mem is None else self.mem.s_peek(env)

    def act(self, m, lv, h):
        with torch.no_grad():
            logits, v, hs = self.net.step(torch.from_numpy(m[None]), torch.from_numpy(lv[None]), h)
            p = torch.softmax(logits[0], 0).double().numpy()
        return int(self.rng.choice(5, p=p / p.sum())), float(v[0]), hs[-1]

    def life(self, env, ls, world, seed, max_total):
        env.start(ls, world, seed)
        if self.mem is not None:
            self.mem.start_life()
        h = self.net.h0()
        seg = {"m": [], "lv": [], "a": [], "r": []}
        h_seg = h
        while not env.done() and self.total < max_total:
            if env.t() + 1 in env.pw.wins:
                self.onsetE.append(env.E())
            s_val = self.felt(env)
            m, lv = env.obs(), levels(env, s_val)
            a_net, _, h_next = self.act(m, lv, h)
            d0 = (s_val ** 2 + env.f() ** 2) if self.hurts else env.drive()
            a, cur, _ = env.step(a_net)
            if self.hurts:
                sp = self.peek_s(env)
                d1 = sp ** 2 + env.f() ** 2
            else:
                d1 = env.drive()
            if env.dead():
                d1 = D_MAX
            r = 10.0 * (d0 - d1) + 0.05 * cur
            for k, x in (("m", m), ("lv", lv), ("a", a), ("r", r)):
                seg[k].append(x)
            h = h_next
            self.total += 1
            if len(seg["a"]) == SEG or env.done() or self.total >= max_total:
                G = 0.0
                if not env.done():
                    s2 = self.peek_s(env)
                    _, G, _ = self.act(env.obs(), levels(env, s2), h)
                self.update(seg, h_seg, G)
                seg = {k: [] for k in seg}
                h = self.net.detach(h)
                h_seg = h
        if self.mem is not None:
            self.mem.end_life(env.dead())
        self.deaths += int(env.dead())
        self.lives += 1

    def update(self, seg, h0, G):
        rets = []
        for r in reversed(seg["r"]):
            G = r + self.gamma * G
            rets.append(G)
        rets = torch.tensor(rets[::-1], dtype=torch.float32)
        m = torch.from_numpy(np.stack(seg["m"]))
        lv = torch.from_numpy(np.stack(seg["lv"]))
        logits, v, _ = self.net.step(m, lv, h0)
        logp = torch.log_softmax(logits, 1)
        a = torch.tensor(seg["a"])
        adv = rets - v
        pol = -(logp[torch.arange(len(a)), a] * adv.detach()).mean()
        val = 0.5 * (adv ** 2).mean()
        ent = -(logp.exp() * logp).sum(1).mean()
        loss = pol + val - self.ent * ent
        self.opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.net.parameters(), 0.5)
        self.opt.step()
        self.updates += 1


# ---------------------------------------------------------------- PPO-LSTM (secondary; amendment A1)
class PPO:
    """PPO with an LSTM cell: rollouts of 256 steps within a life (shorter at its end), GAE (lambda 0.95), 4 epochs over
    4 chunks of 64 steps, each chunk replayed from its stored starting state; clip 0.2, Adam 3e-4, value weight 0.5,
    gradient-norm clip 0.5, advantages normalised per rollout."""
    ROLL, CHUNK, EPOCHS, CLIP, LAM = 256, 64, 4, 0.2, 0.95

    def __init__(self, net, gamma, ent, seed=0, lr=3e-4):
        self.net, self.gamma, self.ent = net, gamma, ent
        self.opt = torch.optim.Adam(net.parameters(), lr=lr)
        self.rng = np.random.default_rng([2026_12_24, seed, 11])
        self.total, self.updates, self.onsetE, self.deaths, self.lives = 0, 0, [], 0, 0
        self.skipped = 0

    def life(self, env, ls, world, seed, max_total):
        env.start(ls, world, seed)
        h = self.net.h0()
        buf = {"m": [], "lv": [], "a": [], "lp": [], "v": [], "r": [], "h": []}
        while not env.done() and self.total < max_total:
            if env.t() + 1 in env.pw.wins:
                self.onsetE.append(env.E())
            if len(buf["a"]) % self.CHUNK == 0:
                buf["h"].append(h)
            m, lv = env.obs(), levels(env, env.s())
            with torch.no_grad():
                logits, v, hs = self.net.step(torch.from_numpy(m[None]), torch.from_numpy(lv[None]), h)
                p = torch.softmax(logits[0], 0).double().numpy()
            a_net = int(self.rng.choice(5, p=p / p.sum()))
            d0 = env.drive()
            a, cur, _ = env.step(a_net)
            d1 = D_MAX if env.dead() else env.drive()
            with torch.no_grad():
                lp = float(torch.log_softmax(logits[0], 0)[a])
            for k, x in (("m", m), ("lv", lv), ("a", a), ("lp", lp), ("v", float(v[0])),
                         ("r", 10.0 * (d0 - d1) + 0.05 * cur)):
                buf[k].append(x)
            h = hs[-1]
            self.total += 1
            if len(buf["a"]) == self.ROLL or env.done() or self.total >= max_total:
                last_v = 0.0
                if not env.done():
                    with torch.no_grad():
                        _, lv_, _ = self.net.step(torch.from_numpy(env.obs()[None]),
                                                  torch.from_numpy(levels(env, env.s())[None]), h)
                    last_v = float(lv_[0])
                self.update(buf, last_v)
                buf = {k: [] for k in buf}
        self.deaths += int(env.dead())
        self.lives += 1

    def update(self, buf, last_v):
        T = len(buf["a"])
        v = np.array(buf["v"] + [last_v])
        adv, g = np.zeros(T), 0.0
        for t in range(T - 1, -1, -1):
            delta = buf["r"][t] + self.gamma * v[t + 1] - v[t]
            g = delta + self.gamma * self.LAM * g
            adv[t] = g
        ret = adv + v[:T]
        advn = (adv - adv.mean()) / (adv.std() + 1e-8) if T > 1 else adv
        m = torch.from_numpy(np.stack(buf["m"]))
        lv = torch.from_numpy(np.stack(buf["lv"]))
        a = torch.tensor(buf["a"])
        lp_old = torch.tensor(buf["lp"], dtype=torch.float32)
        A = torch.tensor(advn, dtype=torch.float32)
        R = torch.tensor(ret, dtype=torch.float32)
        chunks = [(i, min(i + self.CHUNK, T)) for i in range(0, T, self.CHUNK)]
        for _ in range(self.EPOCHS):
            for ci in self.rng.permutation(len(chunks)):
                i, j = chunks[ci]
                logits, vals, _ = self.net.step(m[i:j], lv[i:j], buf["h"][ci])
                logp = torch.log_softmax(logits, 1)
                # A2 (before any PPO data): the log-ratio is capped at +-20. When a reflex overrode the network, the old
                # probability of the action taken can be ~0; the uncapped ratio overflowed to inf and inf * 0 gave NaN.
                ratio = torch.exp(torch.clamp(logp[torch.arange(j - i), a[i:j]] - lp_old[i:j], -20.0, 20.0))
                pol = -torch.min(ratio * A[i:j], torch.clamp(ratio, 1 - self.CLIP, 1 + self.CLIP) * A[i:j]).mean()
                val = 0.5 * ((vals - R[i:j]) ** 2).mean()
                ent = -(logp.exp() * logp).sum(1).mean()
                loss = pol + val - self.ent * ent
                if not torch.isfinite(loss):             # A2: a non-finite loss is skipped and counted, never applied
                    self.skipped += 1
                    continue
                self.opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.net.parameters(), 0.5)
                self.opt.step()
        self.updates += 1


def ppo(seed):
    """PPO-LSTM: its own home phase (Bob's criterion), then 1M in W (to 5M by the plateau rule). 8 seeds (1-8)."""
    set_hparams()
    OUT.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(2000 + seed)
    net, env = Agent("lstm"), Env()
    tr = PPO(net, 0.995, CFG["ent"], seed=seed)
    home_path = OUT / f"ppo_home_0.995_{seed}.pt"
    log, life, t0 = [], 0, time.time()
    if home_path.exists():
        ck = torch.load(home_path, weights_only=False)
        net.load_state_dict(ck["net"])
        tr.opt.load_state_dict(ck["opt"])
    else:
        target = 4_000_000
        while True:
            while tr.total < target:
                life += 1
                tr.life(env, HOME_LANDS + 100_000 * seed + life, "home", seed, target)
            surv, mE = home_survival(net, env, seed)
            log.append({"steps": tr.total, "home_survival": surv, "meanE": mE, "lives": life, "deaths": tr.deaths,
                        "skipped_updates": tr.skipped, "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
            if surv >= 0.9 or target >= 10_000_000:
                break
            target += 1_000_000
        save(home_path, net, {"log": log, "gamma": 0.995, "machine": machine(), "reached": surv >= 0.9,
                              "opt": tr.opt.state_dict()})
    tr.total, tr.onsetE, slog, life, prev = 0, [], [], 0, None
    target = 1_000_000
    while True:
        while tr.total < target:
            life += 1
            tr.life(env, v215.TRAIN_LIVES + 1000 * seed + life, "W", seed, target)
        recent = tr.onsetE[(slog[-1]["n_onset"] if slog else 0):]
        mo = float(np.mean(recent)) if recent else float("nan")
        slog.append({"steps": tr.total, "lives": life, "deaths": tr.deaths, "onsetE_last_1M": mo, "skipped_updates": tr.skipped,
                     "n_onset": len(tr.onsetE), "seconds": round(time.time() - t0)})
        print(json.dumps(slog[-1]), flush=True)
        save(OUT / f"PPO-LSTM-W_{seed}_{target // 1_000_000}M.pt", net, {"log": slog, "machine": machine()})
        plateau = prev is not None and np.isfinite(mo) and np.isfinite(prev) and abs(mo - prev) < 0.02 * abs(prev)
        if target >= 5_000_000 or (target >= 2_000_000 and plateau):
            break
        prev = mo
        target += 1_000_000
    print("ppo done", seed, flush=True)


# ---------------------------------------------------------------- tests
def test_life(net, env, ls, world, seed, mem=None):
    """V2-15's life measures (v215.life_measures) for one life, sampled actions (rng = default_rng(land), as Bob's
    tests), learning off (the memory frozen)."""
    pw = env.start(ls, world, seed)
    if mem is not None:
        mem.start_life()
    rng = np.random.default_rng(ls)
    h = net.h0()
    onset, wint_alive, aut_end = [], [], []
    meals = {"in": [0, 0], "out": [0, 0]}
    Es = []
    while not env.done():
        if env.t() + 1 in pw.wins:
            onset.append(env.E())
        a_now = float(env.state[6])
        E0 = env.E()
        s_val = env.s() if mem is None else mem.observe(env)[1]
        with torch.no_grad():
            logits, _, hs = net.step(torch.from_numpy(env.obs()[None]),
                                     torch.from_numpy(levels(env, s_val)[None]), h)
            p = torch.softmax(logits[0], 0).double().numpy()
        h = hs[-1]
        _, _, ate = env.step(int(rng.choice(5, p=p / p.sum())))
        Es.append(env.E())
        if ate:
            k = "in" if a_now > 0 else "out"
            meals[k][0] += E0 >= E_SET
            meals[k][1] += 1
        t = env.t()
        if any(t == a0 + v215.AUT for a0 in pw.auts) and not env.dead():
            aut_end.append(env.E())
        if any(t == w0 + pw.L for w0 in pw.wins) and not env.dead():
            wint_alive.append(t)
    if mem is not None:
        mem.prev = None
    last_end = max((w0 + pw.L for w0 in pw.wins), default=None)
    t = env.t()
    return {"survived": float(t >= W.LIFE and not env.dead()), "lifespan": t, "onsetE": onset,
            "winters_reached": len(onset), "winters_survived": len(wint_alive),
            "past_last_winter": float(last_end is not None and (t > last_end or (t == last_end and not env.dead()))),
            "aut_endE": aut_end, "meals_in": meals["in"], "meals_out": meals["out"], "auts": pw.auts, "wins": pw.wins,
            "L": pw.L, "meanE": float(np.mean(Es)) if Es else None, "land": ls}


def home_survival(net, env, seed):
    rows = [test_life(net, env, ls, "home", seed) for ls in FRESH]
    return float(np.mean([r["survived"] for r in rows])), float(np.mean([r["meanE"] for r in rows]))


# ---------------------------------------------------------------- jobs
def set_hparams():
    c = json.loads((OUT / "pilot" / "choice.json").read_text())
    CFG.update(lr=c["lr"], ent=c["ent"])


def save(path, net, extra):
    torch.save({"net": net.state_dict(), **extra}, path)


def pilot(lr, ent, seed):
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(seed)
    net, env = Agent(), Env()
    tr = A2C(net, 0.97, lr, ent, seed=seed)
    t0, life = time.time(), 0
    while tr.total < 1_000_000:
        life += 1
        tr.life(env, HOME_LANDS + 100_000 * seed + life, "home", seed, 1_000_000)
    surv, mE = home_survival(net, env, seed)
    row = {"lr": lr, "ent": ent, "seed": seed, "home_survival": surv, "meanE": mE, "lives": life,
           "deaths": tr.deaths, "seconds": round(time.time() - t0), "machine": machine(), "params": n_params(net)}
    with open(d / "pilot.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


def home(seed, gamma, rnn="gru", tag="home", lr=None, ent=None):
    set_hparams()
    OUT.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(seed)
    net, env = Agent(rnn), Env()
    tr = A2C(net, gamma, lr or CFG["lr"], ent if ent is not None else CFG["ent"], seed=seed)
    log, life, t0 = [], 0, time.time()
    target = 4_000_000
    while True:
        while tr.total < target:
            life += 1
            tr.life(env, HOME_LANDS + 100_000 * seed + life, "home", seed, target)
        surv, mE = home_survival(net, env, seed)
        log.append({"steps": tr.total, "home_survival": surv, "meanE": mE, "lives": life, "deaths": tr.deaths,
                    "seconds": round(time.time() - t0)})
        print(json.dumps(log[-1]), flush=True)
        if surv >= 0.9 or target >= 10_000_000:
            break
        target += 1_000_000
    save(OUT / f"{tag}_{gamma}_{seed}.pt", net, {"log": log, "gamma": gamma, "machine": machine(),
                                                 "reached": surv >= 0.9, "opt": tr.opt.state_dict()})
    print("home done", seed, gamma, flush=True)


def season(arm, seed):
    set_hparams()
    gamma, world, with_mem = ARMS[arm]
    ck = torch.load(OUT / f"home_{gamma}_{seed}.pt", weights_only=False)
    torch.manual_seed(1000 + seed)
    net, env = Agent(), Env()
    net.load_state_dict(ck["net"])
    mem = Mem(learn=True) if with_mem else None
    tr = A2C(net, gamma, CFG["lr"], CFG["ent"], mem=mem, hurts=with_mem, seed=1000 + seed)
    tr.opt.load_state_dict(ck["opt"])
    log, life, t0, prev = [], 0, time.time(), None
    target = 1_000_000
    while True:
        while tr.total < target:
            life += 1
            tr.life(env, v215.TRAIN_LIVES + 1000 * seed + life, world, seed, target)
        recent = tr.onsetE[(log[-1]["n_onset"] if log else 0):]          # onset energies of this last 1M steps
        m = float(np.mean(recent)) if recent else float("nan")
        log.append({"steps": tr.total, "lives": life, "deaths": tr.deaths, "onsetE_last_1M": m,
                    "n_onset": len(tr.onsetE), "seconds": round(time.time() - t0)})
        print(json.dumps(log[-1]), flush=True)
        save(OUT / f"{arm}_{seed}_{target // 1_000_000}M.pt", net,
             {"log": log, "mem_w": None if mem is None else mem.w, "mem_vbar": None if mem is None else mem.vbar,
              "machine": machine()})
        plateau = prev is not None and np.isfinite(m) and np.isfinite(prev) and abs(m - prev) < 0.02 * abs(prev)
        if target >= 5_000_000 or (target >= 2_000_000 and plateau):
            break
        prev = m
        target += 1_000_000
    print("season done", arm, seed, flush=True)


def load_brain(brain, seed):
    """brain: 'GRU-HOME-0.97', 'GRU-HOME-0.995', 'PPO-HOME', or an arm with its budget, e.g. 'GRU-0.97-W@1M'."""
    net = Agent("lstm" if brain.startswith("PPO") else "gru")
    mem = None
    if brain == "PPO-HOME":
        ck = torch.load(OUT / f"ppo_home_0.995_{seed}.pt", weights_only=False)
    elif brain.startswith("GRU-HOME-"):
        ck = torch.load(OUT / f"home_{brain.split('-')[-1]}_{seed}.pt", weights_only=False)
    else:
        arm, budget = brain.split("@")
        ck = torch.load(OUT / f"{arm}_{seed}_{budget}.pt", weights_only=False)
        if ck.get("mem_w") is not None:
            mem = Mem(ck["mem_w"], ck["mem_vbar"], learn=False)
    net.load_state_dict(ck["net"])
    net.eval()
    return net, mem


def test(brain, seed, cond):
    net, mem = load_brain(brain, seed)
    env = Env()
    lands = v215.TEST_U if cond == "U" else v215.TEST_W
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
            m = test_life(net, env, ls, cond, seed, mem)
            m.update({"brain": brain, "seed": seed, "cond": cond, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("test", cond, brain, seed, flush=True)


def job(seed, g):
    """One seed and discount: the home phase (skipped if its checkpoint exists), GRU-HOME's tests, then each season
    arm of that discount (skipped if its run finished) with its tests at 1M and at its final budget."""
    gamma = float(g)
    if not (OUT / f"home_{g}_{seed}.pt").exists():
        home(seed, gamma)
    for c in ("W", "U", "AO", "WO"):
        test(f"GRU-HOME-{g}", seed, c)
    for arm, (ga, world, _) in ARMS.items():
        if ga != gamma:
            continue
        if not any((OUT / f"{arm}_{seed}_{k}M.pt").exists() for k in range(2, 6)) and \
                not (OUT / f"{arm}_{seed}_1M.pt").exists():
            season(arm, seed)
        fb = sorted(int(p.stem.split("_")[-1][:-1]) for p in OUT.glob(f"{arm}_{seed}_*M.pt"))
        conds = ("U",) if world == "U" else ("W", "AO", "WO")
        for b in sorted({1, fb[-1]}):
            for c in conds:
                test(f"{arm}@{b}M", seed, c)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(float(a[2]), float(a[3]), int(a[4]))
    elif a[1] == "home":
        home(int(a[2]), float(a[3]))
    elif a[1] == "season":
        season(a[2], int(a[3]))
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4])
    elif a[1] == "ppo":
        ppo(int(a[2]))
        test("PPO-HOME", int(a[2]), "W")
        fb = sorted(int(p.stem.split("_")[-1][:-1]) for p in OUT.glob(f"PPO-LSTM-W_{a[2]}_*M.pt"))
        for b in sorted({1, fb[-1]}):
            test(f"PPO-LSTM-W@{b}M", int(a[2]), "W")
    elif a[1] == "job":
        job(int(a[2]), a[3])
