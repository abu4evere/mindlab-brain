"""V2-24b checks before data (questions.md: the Gymnasium wrapper equals V2-24's Env step for step; reflexes, reward and
ends of life as V2-24; the library's defaults and size; the LSTM state zero at every life; a tiny job end to end).
Writes checks_v224b_<host>.log.   python checks_v224b.py
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v224b  # noqa: E402
from v224b import np, torch, v224, v215, levels, D_MAX, RecurrentPPO  # noqa: E402

LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def result(name, ok, detail=""):
    say(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))
    return ok


def check1():
    """The wrapper = V2-24's Env driven as V2-24's PPO drives it: observations, rewards, executed actions, onset
    energies and the end of life, over whole lives (home and W)."""
    worst, n, bad_end, ok_on = 0.0, 0, 0, True
    for world, base in (("home", v224.HOME_LANDS + 100_000 * 3), ("W", v215.TRAIN_LIVES + 1000 * 3)):
        g = v224b.BobEnv(world, 3, base)
        ref = v224.Env()
        rng = np.random.default_rng(5)
        for life in (1, 2):
            o, _ = g.reset()
            pw = ref.start(base + life, world, 3)
            on = []
            while True:
                ro = np.concatenate([ref.obs().reshape(-1), levels(ref, ref.s())]).astype(np.float32)
                worst = max(worst, float(np.abs(ro - o).max()))
                a = int(rng.integers(5))
                if ref.t() + 1 in pw.wins:
                    on.append(ref.E())
                d0 = ref.drive()
                ae, cur, _ = ref.step(a)
                d1 = D_MAX if ref.dead() else ref.drive()
                r_ref = 10.0 * (d0 - d1) + 0.05 * cur
                o, r, term, trunc, info = g.step(a)
                worst = max(worst, abs(r - r_ref))
                bad_end += int(term != ref.done() or trunc or info["executed"] != ae)
                n += 1
                if term:
                    break
            ok_on = ok_on and on == g.onsetE[-len(on):] if on else ok_on
    return result("1 the wrapper equals V2-24's Env step for step", worst == 0.0 and bad_end == 0 and ok_on,
                  f"{n} steps over 4 lives (home and W); largest difference {worst:g}; end-of-life or executed-action "
                  f"mismatches {bad_end}; onset energies equal {ok_on}")


def check2():
    """The library's defaults and size; the 0.995 arm changes only gamma."""
    e = v224b.BobEnv("home", 1, v224.HOME_LANDS)
    m1, m2 = v224b.make(e, "0.99", 1), v224b.make(e, "0.995", 1)
    got = {k: getattr(m1, k) for k in v224b.DEFAULTS}
    got["learning_rate"] = m1.learning_rate if not callable(m1.learning_rate) else m1.learning_rate(1.0)
    ok = all(abs(float(got[k]) - float(v)) < 1e-12 for k, v in v224b.DEFAULTS.items())
    diff = [k for k in v224b.DEFAULTS if getattr(m1, k) != getattr(m2, k)]
    n = sum(p.numel() for p in m1.policy.parameters())
    return result("2 untouched library defaults; 3,342,982 numbers", ok and diff == ["gamma"] and m2.gamma == 0.995 and
                  n == v224b.N_PARAMS, f"defaults {got}; 0.995 arm differs only in {diff}; numbers {n:,}")


def check3():
    """The LSTM state is zero at the start of every life: in the tests (Rival.h0) and in the library (an episode start
    resets the state); the test agent picks the same actions as the library's own predict."""
    e = v224b.BobEnv("home", 2, v224.HOME_LANDS)
    m = v224b.make(e, "0.99", 2)
    m.learn(256)
    obs = [e.reset()[0]]
    for a in np.random.default_rng(1).integers(0, 5, 30):
        obs.append(e.step(int(a))[0])
    st, rv = None, v224b.Rival(m)
    h = rv.h0()
    same = 0
    for i, o in enumerate(obs):
        a_lib, st = m.predict(o[None], state=st, episode_start=np.array([i == 0]), deterministic=True)
        logits, _, hs = rv.step(torch.from_numpy(o[:-4].reshape(1, 6, 15, 15)), torch.from_numpy(o[-4:][None]), h)
        h = hs[-1]
        same += int(int(a_lib[0]) == int(logits[0].argmax()))
    rnd = (torch.randn(1, 1, 256), torch.randn(1, 1, 256))
    s_rnd = tuple(x.numpy() for x in rnd)
    a1, _ = m.predict(obs[5][None], state=s_rnd, episode_start=np.array([True]), deterministic=True)
    a2, _ = m.predict(obs[5][None], state=None, episode_start=np.array([True]), deterministic=True)
    d1, _ = m.policy.get_distribution(torch.from_numpy(obs[5][None]), rnd, torch.ones(1))
    d2, _ = m.policy.get_distribution(torch.from_numpy(obs[5][None]), rv.h0(), torch.zeros(1))
    reset = torch.allclose(d1.distribution.logits, d2.distribution.logits) and int(a1[0]) == int(a2[0])
    return result("3 the LSTM state is zero at every life; the test agent acts as the library", same == len(obs) and reset,
                  f"{same}/{len(obs)} steps the same action as the library's predict; an episode start resets a random "
                  f"state to zero: {reset}")


def check4():
    """A tiny job end to end: home (256 steps, checked on 2 lands), W and U (256, to 512 by the plateau rule), tests of
    2 lives; then the same job again leaves every file as it was (resume)."""
    tmp = Path(tempfile.mkdtemp())
    out0 = v224b.OUT
    try:
        v224b.OUT = tmp
        v224b.home(1, "0.99", first=256, step=256, last=512, lands=range(910001, 910003))
        for w in ("W", "U"):
            v224b.season(1, "0.99", w, step=256, last=512)
        for brain, c in (("LIB-0.99-HOME", "W"), ("LIB-0.99-W@1M", "W"), ("LIB-0.99-U@1M", "U")):
            v224b.test(brain, 1, c, lands=list(v215.TEST_U if c == "U" else v215.TEST_W)[:2])
        files = sorted(p.name for p in tmp.rglob("*") if p.is_file())
        stamp = {p.name: p.stat().st_mtime for p in tmp.rglob("*") if p.is_file()}
        v224b.home(1, "0.99", first=256, step=256, last=512)
        v224b.season(1, "0.99", "W", step=256, last=512)
        again = {p.name: p.stat().st_mtime for p in tmp.rglob("*") if p.is_file()} == stamp
        rows = sum(len((tmp / "test" / f).read_text().splitlines()) for f in [p.name for p in (tmp / "test").glob("*")])
        ok = "LIB-0.99_home_1.zip" in files and "LIB-0.99-W_1_done.json" in files and rows == 6 and again
        return result("4 a tiny job end to end", ok, f"{len(files)} files; {rows} test lives; a second run changes "
                      f"nothing {again}")
    finally:
        v224b.OUT = out0
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    say("V2-24b checks on", v224b.machine())
    res = [check1(), check2(), check3(), check4()]
    say(f"All: {'PASS' if all(res) else 'FAIL'} ({sum(res)}/{len(res)})")
    (HERE / f"checks_v224b_{v224b.machine()}.log").write_text("\n".join(LOG) + "\n")
