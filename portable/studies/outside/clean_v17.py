"""Fixing four broken pieces: fair swap, real reservoir 1k, and a cleaner recipe (design/memory_outside_v17.md).
  python clean_v17.py same
  EYES= | self | blind python clean_v17.py practice 4
  python clean_v17.py insects_practice 4
  EYES= | self | blind python clean_v17.py race 4 <margin> <clean_way>
  EYES= | self | blind python clean_v17.py show <margin> <clean_way>
  python clean_v17.py insects_race 4 <clean_way>
  python clean_v17.py insects_show <clean_way>
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from copy import deepcopy  # noqa: E402
from pathlib import Path  # noqa: E402

import calm  # noqa: E402
import insects as I  # noqa: E402
import numpy as np  # noqa: E402
import rivals as R  # noqa: E402
from ask import Net, usual  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v17"
INSECTS_OUT = Path(__file__).resolve().parents[2] / "output" / "outside_v17_insects"
WORLDS = R.WORLDS
PLAN = R.PLAN
NEW, OLD, LAST, LOOK, DAY, HEAR, EVERY, EXTRA, AGAINST = (
    R.NEW, R.OLD, R.LAST, R.LOOK, R.DAY, R.HEAR, R.EVERY, 300, R.AGAINST,
)
RACE_SEEDS = range(500, 508)
PRACTICE_SEEDS = range(920, 924)
INSECTS_RACE_SEEDS = range(1300, 1308)
NAMES = (
    "whole time after the first change",
    "back in a known world, 10-100 steps",
    "back in a known world, 10-30 steps",
    "in a new world, 10-100 steps",
    "last 100 steps of every stay",
)


def eyes_tag():
    return calm.HOME.name


def cifar_file(world, way, seed):
    return OUT_BASE / eyes_tag() / world / way / f"{seed}.json"


def insects_file(stream_name, way, seed):
    return INSECTS_OUT / stream_name / way / f"{seed}.npz"


def ensure_seen(seeds, offset):
    calm.HOME.mkdir(parents=True, exist_ok=True)
    for s in seeds:
        target = calm.HOME / f"seen_{s}.npz"
        if not target.exists():
            src = calm.HOME / f"seen_{s - offset}.npz"
            try:
                target.symlink_to(src)
            except FileExistsError:
                pass


def reservoir_insert(mx, my, md, n, room, x1, y1, day_id, seen_before, drop):
    """Uniform reservoir sampling of capacity `room`, keeping `md[:n]` ordered by time."""
    for k in range(len(y1)):
        if n < room:
            mx[n], my[n], md[n] = x1[k], y1[k], day_id
            n += 1
        else:
            r = int(drop.integers(0, seen_before + k + 1))
            if r < room:
                if r < room - 1:
                    mx[r:room - 1] = mx[r + 1:room]
                    my[r:room - 1] = my[r + 1:room]
                    md[r:room - 1] = md[r + 1:room]
                mx[room - 1], my[room - 1], md[room - 1] = x1[k], y1[k], day_id
    return n


def merge_thin_days(md, n, here, fits, before, day_w=None):
    """Merge neighbouring thin old days that have the same verdict."""
    if here <= 0:
        return
    have, first = np.unique(md[:here], return_index=True)
    if len(have) < 2:
        return
    size = np.diff(np.append(first, here))
    k = 0
    for b in range(1, len(have) - 1):
        a1, b1 = have[k], have[b]
        same_w = True if day_w is None else abs(day_w[a1] - day_w[b1]) < 0.05
        if size[k] + size[b] <= DAY and fits[a1] == fits[b1] and before[a1] == before[b1] and same_w:
            md[:n][md[:n] == b1] = a1
            size[k] += size[b]
        else:
            k = b


def cifar_life(world, way, seed, margin=0.05, clean_for_swap="cut", borrowed=None):
    t0 = time.time()
    z = np.load(calm.HOME / f"seen_{seed}.npz")
    dice, start, relive = (np.random.default_rng([seed, k, 2]) for k in range(3))
    others, drop = np.random.default_rng([seed, 7, 2]), np.random.default_rng([seed, 8, 2])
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

    is_res1k = way in ("res1k", "allres1k")
    is_exp1k = way == "catch1k"
    room = 1_000 if (is_res1k or is_exp1k) else 10 ** 9
    cap = min(S * NEW, room + NEW)
    mx, my, md = np.zeros((cap, X.shape[1]), X.dtype), np.zeros(cap, int), np.zeros(cap, int)
    lx, ly = np.zeros((LAST, X.shape[1]), X.dtype), np.zeros(LAST, int)

    is_recent = way.startswith("recent")
    recent_len = 10 if (is_recent and eyes_tag().endswith("_blind")) else 20
    is_swap = way.startswith("swapfair")
    is_clean = way in ("active", "cut", "soft") or (way == "swapfair_clean")
    clean_mode = clean_for_swap if way == "swapfair_clean" else way
    use_active = clean_mode in ("active", "cut", "soft")
    use_cut = clean_mode in ("cut", "soft")
    use_soft = clean_mode == "soft"

    n, seen, right, near = 0, 0, [], None
    fits, before, day_w = np.ones(0, bool), None, np.ones(0, float)
    cur_day, day_count, day_end_seen = 0, 0, [0]
    caught, inner = [], []
    shelf, me, shots, used, reloads = {}, 0, [], [0], 0
    borrowed_set = set(borrowed) if borrowed is not None else set()

    def old_moments(m):
        if way in ("allres1k",):
            return relive.integers(0, n, m)
        if is_recent:
            return relive.integers(n - recent_len, n, m)
        if use_soft:
            vw = np.append(day_w, np.ones(max(0, cur_day + 1 - len(day_w)), float))
            pw = vw[md[:n]]
            s = float(pw.sum())
            if s > 0:
                return relive.choice(n, m, p=pw / s)
            return relive.integers(max(0, n - 20), n, m)
        verdict = np.append(fits, np.ones(max(0, (cur_day if is_clean else seen // DAY) + 1 - len(fits)), bool))
        may = np.flatnonzero(verdict[md[:n]])
        if len(may) == 0:
            return relive.integers(max(0, n - 20), n, m)
        return relive.choice(may, m)

    for t in range(S):
        name = names[plan[int(np.searchsorted(ends, t, "right"))]]
        if t % LOOK == 0:
            right.append(100 * float((net.says(X[:500]) == name[y[:500]]).mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = X[i], name[y[i]]
        x, a, w, extra = x1, y1, np.full(NEW, 1 / NEW), False

        if t % 50 == 0 and is_swap:
            shots = (shots + [(t, deepcopy(net))])[-3:]

        if seen >= LAST:
            if near is None or t % 20 == 0:
                near = usual(net.sees(lx))
            if not is_recent and way != "allres1k" and t % EVERY == 0:
                D = cur_day if is_clean else seen // DAY
                Q, A = lx[-HEAR:], ly[-HEAR:]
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

                    if use_soft:
                        fits = (cnt >= 4) & (bad <= bar * cnt)
                        day_w = np.zeros(D, float)
                        for d_idx in have:
                            if cnt[d_idx] >= 4:
                                excess = max(0.0, bad[d_idx] / cnt[d_idx] - usually) / max(1.0 - usually, 1e-6)
                                day_w[d_idx] = max(0.0, 1.0 - excess / AGAINST) ** 2
                    else:
                        fits = (cnt < 4) | (bad <= bar * cnt)
                        if not use_cut:
                            fits[-1] |= (D * DAY > seen - HEAR)

                    if before is None:
                        before = fits.copy()

                    if use_active:
                        des = np.asarray(day_end_seen[:len(before)])
                        old = have[(have < len(before)) & (des[have] <= seen - HEAR)]
                        cool_ok = (not caught) or (t - caught[-1] >= HEAR // NEW)
                        act = old[before[old]]
                        slp = old[~before[old]]
                        dropped = (len(act) >= 3) and ((~fits[act]).mean() > 0.5)
                        woke = (len(slp) >= 3) and (fits[slp].sum() >= 3)
                        changed = cool_ok and (dropped or woke)
                    else:
                        old = have[have < len(before) - 1]
                        changed = (fits[old] != before[old]).mean() > .5 if len(old) else False
                        dropped = False

                    if len(old) >= 5 and changed:
                        before = fits.copy()
                        caught.append(t)
                        extra = (way != "swapfair")
                        if use_cut:
                            cut_at = max(0, n - 20)
                            in_cur = np.flatnonzero(md[:n] == cur_day)
                            if len(in_cur) > 0 and in_cur[0] < cut_at:
                                closed_day = cur_day
                                md[cut_at:n] = cur_day + 1
                                day_end_seen[closed_day] = seen - (n - cut_at)
                                cur_day += 1
                                day_end_seen.append(seen)
                                day_count = n - cut_at
                                fits = np.append(fits, not dropped)
                                before = np.append(before, not dropped)
                                if use_soft:
                                    day_w = np.append(day_w, 0.0 if dropped else 1.0)
                        if is_swap:
                            cur_score = float((net.says(lx[-HEAR:]) == A).mean())
                            score = {k: float((v.says(lx[-HEAR:]) == A).mean()) for k, v in shelf.items() if k != me}
                            shelf[me] = [v for s, v in shots if s <= t - 50][-1]
                            best = max(score, key=score.get) if score else None
                            if best is not None and score[best] >= cur_score + margin:
                                me, net = best, deepcopy(shelf[best])
                                reloads += 1
                            else:
                                me = max(used) + 1
                            used.append(me)
                            shots = [(t - 50, deepcopy(net))]
                    elif len(fits) > len(before):
                        before = np.append(before, fits[len(before):])

                    if room < 10 ** 9 and t % DAY == 0:
                        merge_thin_days(md, n, here, fits, before, day_w if use_soft else None)

            if extra or t in borrowed_set:
                for _ in range(EXTRA):
                    j = old_moments(OLD)
                    net.learn(mx[j], my[j], np.full(OLD, 1 / OLD))
            j = old_moments(OLD)
            x, a, w = np.vstack([x1, mx[j]]), np.append(y1, my[j]), np.append(np.full(NEW, .5 / NEW), np.full(OLD, .5 / OLD))

        net.learn(x, a, w)
        if is_res1k:
            n = reservoir_insert(mx, my, md, n, room, x1, y1, cur_day if is_clean else seen // DAY, seen, drop)
        else:
            mx[n:n + NEW], my[n:n + NEW], md[n:n + NEW] = x1, y1, (cur_day if is_clean else seen // DAY)
            n += NEW
        lx, ly = np.vstack([lx[NEW:], x1]), np.append(ly[NEW:], y1)
        seen += NEW
        if is_clean:
            day_end_seen[cur_day] = seen
            day_count += NEW
            if day_count >= DAY:
                cur_day += 1
                day_end_seen.append(seen)
                day_count = 0

        if seen % DAY == 0:
            P = net.sees(lx[-DAY:])
            q = (P ** 2).sum(1)
            inner.append(float((ly[-DAY:][(q[:, None] - 2 * P @ P.T + q + 1e9 * np.eye(DAY)).argmin(1)] != ly[-DAY:]).mean()))

        if is_exp1k and n > room:
            keep = np.delete(np.arange(n), drop.choice(n, n - room, replace=False))
            mx[:room], my[:room], md[:room], n = mx[keep], my[keep], md[keep], room

    return dict(
        right=np.round(right, 2).tolist(),
        ends=ends.tolist(),
        caught=caught,
        used=used,
        reloads=reloads,
        sec=round(time.time() - t0, 2),
    )


def run_cifar_job(job):
    world, way, seed, margin, clean_for_swap, borrow_way = job
    p = cifar_file(world, way, seed)
    if p.exists():
        return job, round(json.loads(p.read_text()).get("sec", 0), 1)
    borrowed = None
    if borrow_way is not None:
        borrowed = json.loads(cifar_file(world, borrow_way, seed).read_text())["caught"]
    res = cifar_life(world, way, seed, margin=margin, clean_for_swap=clean_for_swap, borrowed=borrowed)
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


class CleanInsects:
    """Insects runner supporting `long` (exact match to insects.py) plus `active`, `cut`, `soft`, and `res2k`."""
    def __init__(self, start, relive, drop, wide, room, way="long"):
        self.net = Net(start, (wide, 128, 10))
        self.relive, self.drop, self.way, self.room = relive, drop, way, room
        self.is_res2k = way.endswith("_res2k")
        self.base_way = way[:-6] if self.is_res2k else way
        self.use_active = self.base_way in ("active", "cut", "soft")
        self.use_cut = self.base_way in ("cut", "soft")
        self.use_soft = self.base_way == "soft"

        self.x = np.zeros((room, wide), np.float32)
        self.y = np.zeros(room, int)
        self.d = np.zeros(room, int)
        self.lx = np.zeros((DAY, wide), np.float32)
        self.ly = np.zeros(DAY, int)
        self.n, self.seen, self.t = 0, 0, 0
        self.near, self.fits, self.before, self.day_w = None, np.ones(0, bool), None, np.ones(0, float)
        self.cur_day, self.day_count, self.day_end_seen = 0, 0, [0]
        self.inner, self.caught = [], []

    def says(self, x):
        return self.net.says(x)

    def old(self, m):
        if self.base_way in ("all",):
            return self.relive.integers(0, self.n, m)
        if self.base_way == "recent":
            return self.relive.integers(max(0, self.n - I.RECENT), self.n, m)
        if self.use_soft:
            vw = np.append(self.day_w, np.ones(max(0, self.cur_day + 1 - len(self.day_w)), float))
            pw = vw[self.d[:self.n]]
            s = float(pw.sum())
            if s > 0:
                return self.relive.choice(self.n, m, p=pw / s)
            return self.relive.integers(max(0, self.n - 20), self.n, m)
        d_cur = self.cur_day if self.use_active else self.seen // DAY
        verdict = np.append(self.fits, np.ones(max(0, d_cur + 1 - len(self.fits)), bool))
        may = np.flatnonzero(verdict[self.d[:self.n]])
        if len(may) == 0:
            return self.relive.integers(max(0, self.n - 20), self.n, m)
        return self.relive.choice(may, m)

    def judge(self):
        D = self.cur_day if self.use_active else self.seen // DAY
        here = int(np.searchsorted(self.d[:self.n], D))
        if here <= 0:
            return False
        Q_raw = self.lx[-HEAR:]
        A = self.ly[-HEAR:]
        Q, M = self.net.sees(Q_raw), self.net.sees(self.x[:here])
        dist = (Q ** 2).sum(1)[:, None] - 2 * Q @ M.T + (M ** 2).sum(1)
        have, first = np.unique(self.d[:here], return_index=True)
        low = np.minimum.reduceat(dist, first, 1)
        hit = dist == np.repeat(low, np.diff(np.append(first, here)), 1)
        nearest = np.minimum.reduceat(np.where(hit, np.arange(here), here), first, 1)
        other = self.y[nearest] != A[:, None]
        close = low <= self.near
        cnt, bad = np.zeros(D, int), np.zeros(D, int)
        cnt[have], bad[have] = close.sum(0), (close & other).sum(0)
        usually = float(np.median(self.inner[-10:])) if self.inner else 0.
        bar = usually + AGAINST * (1 - usually)

        if self.use_soft:
            self.fits = (cnt >= 4) & (bad <= bar * cnt)
            self.day_w = np.zeros(D, float)
            for d_idx in have:
                if cnt[d_idx] >= 4:
                    excess = max(0.0, bad[d_idx] / cnt[d_idx] - usually) / max(1.0 - usually, 1e-6)
                    self.day_w[d_idx] = max(0.0, 1.0 - excess / AGAINST) ** 2
        else:
            self.fits = (cnt < 4) | (bad <= bar * cnt)
            if not self.use_cut:
                self.fits[-1] |= D * DAY > self.seen - HEAR

        if self.before is None:
            self.before = self.fits.copy()

        if self.use_active:
            des = np.asarray(self.day_end_seen[:len(self.before)])
            old = have[(have < len(self.before)) & (des[have] <= self.seen - HEAR)]
            cool_ok = (not self.caught) or (self.t - self.caught[-1] >= HEAR // NEW)
            act = old[self.before[old]]
            slp = old[~self.before[old]]
            dropped = (len(act) >= 3) and ((~self.fits[act]).mean() > 0.5)
            woke = (len(slp) >= 3) and (self.fits[slp].sum() >= 3)
            changed = cool_ok and (dropped or woke)
        else:
            k = len(self.before) - 1
            old = have[have < k]
            changed = (self.fits[old] != self.before[old]).mean() > .5 if k else False
            dropped = False

        if len(old) >= 5 and changed:
            self.before = self.fits.copy()
            self.caught.append(self.t)
            if self.use_cut:
                cut_at = max(0, self.n - 20)
                in_cur = np.flatnonzero(self.d[:self.n] == self.cur_day)
                if len(in_cur) > 0 and in_cur[0] < cut_at:
                    closed_day = self.cur_day
                    self.d[cut_at:self.n] = self.cur_day + 1
                    self.day_end_seen[closed_day] = self.seen - (self.n - cut_at)
                    self.cur_day += 1
                    self.day_end_seen.append(self.seen)
                    self.day_count = self.n - cut_at
                    self.fits = np.append(self.fits, not dropped)
                    self.before = np.append(self.before, not dropped)
                    if self.use_soft:
                        self.day_w = np.append(self.day_w, 0.0 if dropped else 1.0)
            if self.is_res2k and self.t % DAY == 0:
                merge_thin_days(self.d, self.n, here, self.fits, self.before, self.day_w if self.use_soft else None)
            return True

        if len(self.fits) > len(self.before):
            self.before = np.append(self.before, self.fits[len(self.before):])
        if self.is_res2k and self.t % DAY == 0:
            merge_thin_days(self.d, self.n, here, self.fits, self.before, self.day_w if self.use_soft else None)
        return False

    def learn(self, x1, y1):
        x, a, w, extra = x1, y1, np.full(NEW, 1 / NEW), False
        if self.seen >= LAST:
            if self.base_way not in ("plain", "recent", "all"):
                if self.near is None or self.t % 20 == 0:
                    self.near = usual(self.net.sees(self.x[self.n - LAST:self.n]) if not self.is_res2k else self.net.sees(self.lx[-LAST:]))
                if self.t % EVERY == 0:
                    extra = self.judge()
            if self.base_way != "plain":
                for _ in range(EXTRA if extra else 0):
                    j = self.old(OLD)
                    self.net.learn(self.x[j], self.y[j], np.full(OLD, 1 / OLD))
                j = self.old(OLD)
                x, a, w = np.vstack([x1, self.x[j]]), np.append(y1, self.y[j]), np.append(np.full(NEW, .5 / NEW), np.full(OLD, .5 / OLD))
        self.net.learn(x, a, w)
        d_id = self.cur_day if self.use_active else self.seen // DAY
        if self.is_res2k:
            self.n = reservoir_insert(self.x, self.y, self.d, self.n, self.room, x1, y1, d_id, self.seen, self.drop)
        else:
            s = slice(self.n, self.n + NEW)
            self.x[s], self.y[s], self.d[s] = x1, y1, d_id
            self.n += NEW
        self.lx = np.vstack([self.lx[NEW:], x1])
        self.ly = np.append(self.ly[NEW:], y1)
        self.seen += NEW
        self.t += 1
        if self.use_active:
            self.day_end_seen[self.cur_day] = self.seen
            self.day_count += NEW
            if self.day_count >= DAY:
                self.cur_day += 1
                self.day_end_seen.append(self.seen)
                self.day_count = 0
        if self.seen % DAY == 0:
            P = self.net.sees(self.lx[-DAY:])
            q = (P ** 2).sum(1)
            self.inner.append(float((self.ly[-DAY:][(q[:, None] - 2 * P @ P.T + q + 1e9 * np.eye(DAY)).argmin(1)] != self.ly[-DAY:]).mean()))


def run_insects_job(job):
    stream_name, way, seed = job
    p = insects_file(stream_name, way, seed)
    if p.exists():
        z = np.load(p)
        return f"{stream_name[:6]} {way:12s} {seed}  from_first {100 * z['right'].mean():5.2f}  whole {100 * z['right'][I.START:].mean():5.2f}  signs {len(z['caught'])}  {float(z['sec']):.1f} s"
    t0 = time.time()
    X, y = I.stream(stream_name, I.READY)
    start, relive, drop = (np.random.default_rng([seed, k, 12]) for k in (1, 2, 8))
    room = 2_000 if way.endswith("_res2k") else len(X) + NEW
    brain = CleanInsects(start, relive, drop, 33, room, way)
    right = np.zeros(len(X), bool)
    for a in range(0, len(X) - NEW + 1, NEW):
        x1, y1 = X[a:a + NEW], y[a:a + NEW]
        right[a:a + NEW] = brain.says(x1) == y1
        brain.learn(x1, y1)
    sec = round(time.time() - t0, 2)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p, right=right, caught=np.array(brain.caught), sec=np.array(sec))
    return f"{stream_name[:6]} {way:12s} {seed}  from_first {100 * right.mean():5.2f}  whole {100 * right[I.START:].mean():5.2f}  signs {len(brain.caught)}  {sec:.1f} s"


def same_check():
    p_cifar = calm.HOME.parent / f"{calm.HOME.name}_long" / "turned" / "catch" / "100.json"
    if p_cifar.exists():
        old = json.loads(p_cifar.read_text())
        new = cifar_life("turned", "long", 100)
        print("CIFAR long bit-identical:", old["right"] == new["right"] and old["caught"] == new["caught"])
    else:
        print("CIFAR old file not found at", p_cifar)
    p_ins = I.OUT / I.RACE / "long" / "1200.npz"
    if p_ins.exists():
        old_z = np.load(p_ins)
        X, y = I.stream(I.RACE, I.READY)
        start, relive, drop = (np.random.default_rng([1200, k, 12]) for k in (1, 2, 8))
        brain = CleanInsects(start, relive, drop, 33, len(X) + NEW, "long")
        right = np.zeros(len(X), bool)
        for a in range(0, len(X) - NEW + 1, NEW):
            right[a:a + NEW] = brain.says(X[a:a + NEW]) == y[a:a + NEW]
            brain.learn(X[a:a + NEW], y[a:a + NEW])
        print("INSECTS long bit-identical:", bool((right == old_z["right"]).all()) and brain.caught == old_z["caught"].tolist())
    else:
        print("INSECTS old file not found at", p_ins)


def cifar_practice(workers):
    ensure_seen(PRACTICE_SEEDS, 20)
    jobs = []
    for s in PRACTICE_SEEDS:
        for w in WORLDS:
            for way, m, bw in (
                ("long", 0.05, None),
                ("swapfair_long_m0", 0.00, None),
                ("swapfair_long_m5", 0.05, None),
                ("swapfair_long_m10", 0.10, None),
                ("catch1k", 0.05, None),
                ("res1k", 0.05, None),
                ("active", 0.05, None),
                ("cut", 0.05, None),
                ("soft", 0.05, None),
            ):
                jobs.append((w, way if not way.startswith("swapfair_long") else way, s, m, "cut", bw))
    # Map swapfair_long_m* cleanly via margin in a wrapper
    def run_p(job):
        w, way, s, m, cswap, bw = job
        real_way = "swapfair_long" if way.startswith("swapfair_long_") else way
        p = cifar_file(w, way, s)
        if p.exists():
            return job, json.loads(p.read_text()).get("sec", 0)
        res = cifar_life(w, real_way, s, margin=m, clean_for_swap=cswap, borrowed=None)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(res))
        return job, res["sec"]

    with ProcessPoolExecutor(workers) as ex:
        for j, sec in ex.map(run_p, jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:18s} {j[2]}  {sec:.1f} s", flush=True)
        # allres1k borrows res1k signs
        all_jobs = [(w, "allres1k", s, 0.05, "cut", "res1k") for s in PRACTICE_SEEDS for w in WORLDS]
        for j, sec in ex.map(run_cifar_job, all_jobs):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:18s} {j[2]}  {sec:.1f} s", flush=True)

    ways = ("long", "swapfair_long_m0", "swapfair_long_m5", "swapfair_long_m10", "catch1k", "res1k", "allres1k", "active", "cut", "soft")
    for w in WORLDS:
        print(f"\n{eyes_tag()} {w} practice (4 lives):")
        print(f"{'way':18s} {'whole':>7s} {'back':>7s} {'new':>7s} {'signs':>6s} {'reloads':>8s}")
        for way in ways:
            V = np.array([cifar_parts(w, way, s) for s in PRACTICE_SEEDS]).mean(0)
            J = [json.loads(cifar_file(w, way, s).read_text()) for s in PRACTICE_SEEDS]
            sg = np.mean([len(j["caught"]) for j in J])
            rl = np.mean([j.get("reloads", 0) for j in J])
            print(f"{way:18s} {V[0]:7.2f} {V[1]:7.2f} {V[3]:7.2f} {sg:6.1f} {rl:8.1f}")


def cifar_race(workers, margin, clean_way):
    ensure_seen(RACE_SEEDS, 500)
    base_ways = ["long", "swapfair", "swapfair_long", "catch1k", "res1k"]
    if clean_way != "none":
        base_ways += [clean_way, "swapfair_clean"]
    with ProcessPoolExecutor(workers) as ex:
        jobs1 = [(w, way, s, margin, clean_way, None) for s in RACE_SEEDS for w in WORLDS for way in base_ways]
        for j, sec in ex.map(run_cifar_job, jobs1):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)
        jobs2 = (
            [(w, "allres1k", s, margin, clean_way, "res1k") for s in RACE_SEEDS for w in WORLDS]
            + [(w, "recent_best", s, margin, clean_way, "long") for s in RACE_SEEDS for w in WORLDS]
            + [(w, "recent_plain", s, margin, clean_way, None) for s in RACE_SEEDS for w in WORLDS]
        )
        for j, sec in ex.map(run_cifar_job, jobs2):
            print(f"{eyes_tag():20s} {j[0]:7s} {j[1]:16s} {j[2]}  {sec:.1f} s", flush=True)
    cifar_show(clean_way)


def ci99(d, seed=0):
    pick = np.random.default_rng(seed).integers(len(d), size=(10_000, len(d)))
    lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
    return float(d.mean()), float(lo), float(hi)


def cifar_show(clean_way):
    ways = ["long", "swapfair", "swapfair_long", "catch1k", "res1k", "allres1k", "recent_best", "recent_plain"]
    if clean_way != "none":
        ways += [clean_way, "swapfair_clean"]
    for w in WORLDS:
        V = {way: np.array([cifar_parts(w, way, s) for s in RACE_SEEDS]) for way in ways}
        print(f"\n{eyes_tag()}, {w}, 8 nets (seeds 500-507):")
        print(f"{'':38s}" + "".join(f"{way:>14s}" for way in ways))
        for i, name in enumerate(NAMES):
            print(f"{name:38s}" + "".join(f"{V[way][:, i].mean():14.2f}" for way in ways))
        J_info = {way: [json.loads(cifar_file(w, way, s).read_text()) for s in RACE_SEEDS] for way in ways}
        print(f"{'signs':38s}" + "".join(f"{np.mean([len(j['caught']) for j in J_info[way]]):14.1f}" for way in ways))
        print(f"{'reloads':38s}" + "".join(f"{np.mean([j.get('reloads', 0) for j in J_info[way]]):14.1f}" for way in ways))
        print(f"{'sec/life':38s}" + "".join(f"{np.mean([j.get('sec', 0) for j in J_info[way]]):14.1f}" for way in ways))
        pairs = [("long", "swapfair"), ("long", "swapfair_long"), ("res1k", "catch1k"), ("res1k", "allres1k")]
        if clean_way != "none":
            pairs += [(clean_way, "long"), (clean_way, "recent_best"), (clean_way, "recent_plain"), (clean_way, "swapfair_long"), (clean_way, "swapfair_clean")]
        for a, b in pairs:
            parts_str = []
            for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                m, lo, hi = ci99(V[a][:, idx] - V[b][:, idx])
                tag = " CLEAR" if lo > 0 else " WORSE" if hi < 0 else ""
                parts_str.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}]{tag}")
            print(f"  {a} minus {b:14s}: " + "  |  ".join(parts_str))


def insects_practice(workers):
    ways = ("long", "active", "cut", "soft", "active_res2k", "cut_res2k", "soft_res2k", "recent")
    with ProcessPoolExecutor(workers) as ex:
        for line in ex.map(run_insects_job, [(I.PRACTICE, way, 1190) for way in ways]):
            print(line, flush=True)


def insects_race(workers, clean_way):
    ways = ("long", clean_way, f"{clean_way}_res2k", "all", "plain", "recent")
    with ProcessPoolExecutor(workers) as ex:
        for line in ex.map(run_insects_job, [(I.RACE, way, s) for way in ways for s in INSECTS_RACE_SEEDS]):
            print(line, flush=True)
    insects_show(clean_way)


def insects_show(clean_way):
    ways = ("long", clean_way, f"{clean_way}_res2k", "all", "plain", "recent")
    y = np.unique(np.loadtxt(I.DATA / f"{I.RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(insects_file(I.RACE, w, s))["right"] for s in INSECTS_RACE_SEEDS]) * 100. for w in ways}
    S_sec = {w: np.mean([float(np.load(insects_file(I.RACE, w, s))["sec"]) for s in INSECTS_RACE_SEEDS]) for w in ways}
    print("\nMean seconds per life:", {k: round(v, 1) for k, v in S_sec.items()})
    at = np.arange(n)
    for view, may in (("all moments", np.ones(n, bool)), ("without rows >= 20", row < 20)):
        parts = {"from_first": may, "whole": may & (at >= I.START), "new": may & (at >= I.START) & (at < I.TURN), "known": may & (at >= I.TURN)}
        print(f"\n{view}:\n{'':14s}" + "".join(f"{w:>14s}" for w in ways))
        for k, m in parts.items():
            print(f"{k:14s}" + "".join(f"{V[w][:, m].mean():14.2f}" for w in ways))
        fast_w = f"{clean_way}_res2k"
        for b in ("long", "all", "plain", "recent"):
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V[fast_w] - V[b]
                nets = D[:, m].mean(1)
                blk = at // I.BLOCK
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                m1, a1, b1 = ci99(nets, 0)
                _, a2, b2 = ci99(blocks, 1)
                word = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {word}")
            print(f"  {fast_w} minus {b:6s}: " + " | ".join(out))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "same":
        same_check()
    elif cmd == "practice":
        cifar_practice(int(sys.argv[2]))
    elif cmd == "insects_practice":
        insects_practice(int(sys.argv[2]))
    elif cmd == "race":
        cifar_race(int(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif cmd == "show":
        cifar_show(sys.argv[3])
    elif cmd == "insects_race":
        insects_race(int(sys.argv[2]), sys.argv[3])
    elif cmd == "insects_show":
        insects_show(sys.argv[2])
