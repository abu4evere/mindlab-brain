"""A drawing of Bob's real brain at one moment of his life (24 Dec 2026, asked by the creator).   python draw.py 4024, and for the website, bigger words and fewer of them: python draw.py 4024 web
For the moving picture on the website (26 Dec 2026): python draw.py 4024 web start  = the same drawing before anything runs through it, and bob_brain_4024_play.json = the same lines and cells as numbers.
Everything in it is read from a living Bob with the fly's cells after 2,000 to 3,000 steps at home: his real wires and what his cells say at that moment. Nothing is made up and nothing is smoothed.
What is drawn as one line: senses -> picture goes through 16 in-between numbers that only add up, so both steps are multiplied into one wire. Cells -> move is what the cell adds to the change of hunger he expects from that move
(for one move this is one plain number per cell). His move itself comes from imagining 3 steps ahead with his scorer; that part is not drawn."""
import json
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, to_rgb  # noqa: E402

UP, DOWN, MID, INK, SOFT, GREEN = "#2563ae", "#e0641f", "#dcdcdc", "#191919", "#666666", "#0a8f1f"
PAPER = "#f4eddf"
MAP = LinearSegmentedColormap.from_list("b", [DOWN, "#f3c3a5", MID, "#a9c4e4", UP])


def moment(seed):
    """He lives at home; the first good bite after step 2,000 with at least 0.4 hunger is the moment we draw."""
    L = M.life(seed, "fly")
    ag, seen, act, learn = L.ag, [], L.ag.act, L.ag.learn
    n = [0]

    def look(o):
        h, needs = ag.h.copy(), ag.prev_needs
        a = act(o)
        if n[0] >= 2_000 and not seen:
            p = {q: {k: v.copy() for k, v in d.items()} for q, d in ag.parts(0).items()}
            look.now = dict(x=np.append(o.senses, ag._pending["dneeds"]), h=h, z=ag._pending["z"].copy(), a=a, p=p, step=n[0], hunger=float(o.needs[0]))
        n[0] += 1
        return a

    def after(o, a, x):
        learn(o, a, x)
        if n[0] > 2_000 and not seen and L.world.ate == L.world.good and L.world.ate >= 0 and o.needs[0] >= 0.4:
            seen.append(dict(look.now, after=ag.last_z_after.copy(), err=ag.last_err_m, did=float(x.needs[0] - o.needs[0]), good=L.world.good, look=L.world.look))
    ag.act, ag.learn = look, after
    L.go((0,), 0, 3_000)
    return seen[0], M.cells("fly", 200, seed)


def wires(m, cells):
    W, b, k = cells
    p = m["p"]
    inp = p["in-and-out part"]["inp.W"] @ p["senses"]["W_n"][:16]                       # 33 x 24
    g = m["z"] @ W + b
    fly = np.maximum(g - np.sort(g)[-k], 0)                                              # as in core.cpp: heard is what is above the k-th strongest, so k - 1 cells speak
    e, A, H = p["in-and-out part"]["act_emb"], p["predictor"], p["need head"]
    al = e @ A["lin_a.W"] + A["lin_a.b"]                                                 # move x 32
    out = (A["lin_z.W"] @ (al * H["lin_on.W"][:, 0]).T) + H["lin_sn.W"][:224]             # 224 x 3: what one unit of each cell adds to the hunger he expects
    c = np.concatenate([m["z"], fly])
    want = c @ out + (A["lin_z.b"] * al) @ H["lin_on.W"][:, 0] + H["lin_on.b"][0] + e @ H["lin_sn.W"][224:, 0] + H["lin_sn.b"][0]
    return inp, p["senses"]["U_n"], W, fly, out, want


def check(m, want, fly):
    """Against the engine: with my numbers I work out how wrong his prediction was in this step, and compare with what the engine itself noted."""
    p, z = m["p"], np.concatenate([m["z"], fly])
    A, e = p["predictor"], p["in-and-out part"]["act_emb"][m["a"]]
    f = (z @ A["lin_z.W"] + A["lin_z.b"]) * (e @ A["lin_a.W"] + A["lin_a.b"])
    nxt = f @ A["lin_o.W"] + A["lin_o.b"] + np.concatenate([z, e]) @ A["lin_s.W"] + A["lin_s.b"]
    err = (((nxt - m["after"]) ** 2).sum() + (want[m["a"]] - m["did"]) ** 2) / 25
    print("error of his prediction, by hand", err, "engine", m["err"])
    assert abs(err - m["err"]) < 1e-9 * max(1, abs(err))


def draw(seed, out, web=False, start=False):
    """start: his wires only, nothing runs through them yet; everything that runs is written to a json file, in points of the picture (1560 wide), as the full drawing has it."""
    m, cells = moment(seed)
    inp, U, W, fly, toward, want = wires(m, cells)
    check(m, want, fly)
    paper = PAPER if web else "white"
    fig = plt.figure(figsize=(12, 10.4) if web else (15, 11.6), dpi=130 if web else 170, facecolor=paper)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(**(dict(xlim=(-3.86, 3.24), ylim=(-3.1, 2.95)) if web else dict(xlim=(-3.75, 3.75), ylim=(-2.72, 3.08))))
    ax.axis("off")
    ang = np.pi / 2 - 2 * np.pi * np.arange(24) / 24
    ring = 1.12 * np.c_[np.cos(ang), np.sin(ang)]
    ang = np.pi / 2 - 2 * np.pi * np.arange(200) / 200
    outer = 2.02 * np.c_[np.cos(ang), np.sin(ang)]
    y = np.concatenate([2.2 - 0.56 * np.repeat(np.arange(8), 4) - 0.105 * np.tile(np.arange(4), 8), [-2.32]])
    left = np.c_[np.full(33, -2.95), y]
    right = np.array([[2.5 if web else 2.72, k] for k in (1.05, 0.0, -1.05)])

    px = lambda q: np.c_[(q[:, 0] + 3.86) / 7.1 * 1560, (2.95 - q[:, 1]) / 6.05 * 1352].round().astype(int)
    play = {}

    def lines(A, B, w, now, faint, bright, width, order, bend=0.0, name=""):
        """w = the wire, now = what runs through it at this moment."""
        i, j = np.nonzero(np.abs(w) > 0)
        a, b = A[i], B[j]
        if bend:
            t = np.linspace(0, 1, 14)[None, :, None]
            c = (a + b) / 2 * (1 - bend)
            seg = (1 - t) ** 2 * a[:, None] + 2 * t * (1 - t) * c[:, None] + t**2 * b[:, None]
        else:
            seg = np.stack([a, b], 1)
        for v, top, wide in ((w[i, j], faint, 0.5), (now[i, j], bright, width)):
            s = np.abs(v) / (np.percentile(np.abs(v[v != 0]), 98) if (v != 0).any() else 1)
            s = np.minimum(s, 1)
            keep = s > 0.04
            if start and v is not w[i, j] and wide != 0.5:
                play[name] = dict(alpha=bright, width=width, bend=bend, lines=np.c_[px(a[keep]), px(b[keep]), np.sign(v[keep]).astype(int) * (100 * s[keep]).round().astype(int)].tolist())
                continue
            rgb = np.array([to_rgb(UP) if q > 0 else to_rgb(DOWN) for q in v[keep]]).reshape(-1, 3)
            ax.add_collection(LineCollection(seg[keep], colors=np.c_[rgb, top * s[keep]], linewidths=0.25 + wide * s[keep], zorder=order, capstyle="round"))

    x, z = m["x"], m["z"]
    lines(ring, outer, W, W * z[:, None] * (fly > 0), 0.10, 0.75, 1.1, 1, name="picture to fly")
    lines(left, ring, inp, inp * x[:, None], 0.16, 0.9, 1.9, 2, name="senses to picture")
    lines(ring, ring, U * (1 - np.eye(24)), U * m["h"][:, None] * (1 - np.eye(24)), 0.10, 0.6, 1.1, 3, bend=0.55, name="picture before to picture")
    lines(ring, right, toward[:24], toward[:24] * z[:, None], 0.0, 0.8, 1.6, 4, name="picture to moves")
    lines(outer, right, toward[24:] * (fly > 0)[:, None], toward[24:] * fly[:, None], 0.0, 0.9, 1.8, 4, name="fly to moves")

    speaks = (fly > 0) & (not start)
    cell = MAP((np.clip(z / np.abs(z).max(), -1, 1) + 1) / 2)
    ax.scatter(*outer.T, s=np.where(speaks, 95, 15), c=np.where(speaks, UP, "#c9c9c9"), edgecolors="white", linewidths=0.8, zorder=6)
    ax.scatter(*ring.T, s=430, c="#e4e0d8" if start else cell, edgecolors="white", linewidths=1.6, zorder=7)
    v = np.clip(x / np.abs(x[:32]).max(), -1, 1)
    v[32] = np.sign(x[32])
    ax.scatter(*left.T, s=np.where(x != 0, 95, 34), c=np.where(x[:, None] != 0, MAP((v + 1) / 2), to_rgb("#e4e4e4") + (1,)), edgecolors="white", linewidths=0.7, zorder=7)
    ax.scatter(*right.T, s=1500, c=["white" if a != m["a"] or start else GREEN for a in range(3)], edgecolors=INK, linewidths=1.8, zorder=7)

    say = lambda x, y, t, **k: ax.text(x, y, t, **{"fontsize": 23, "color": INK, "va": "center", "family": "Georgia", "zorder": 9, **k})
    pad = dict(boxstyle="round,pad=0.12", fc=paper, ec="none", alpha=0.88)
    if web:
        seen = [int(np.argmax(x[4 * r:4 * r + 4])) for r in range(8)]
        for r, name in enumerate(("ahead", "", "right", "", "behind", "", "left", "")):
            food = seen[r] >= 2
            if name:
                say(-3.06, 2.2 - 0.56 * r - 0.16 - 0.05 * food, name + (":\nfood" if food else ""), ha="right", weight="bold" if food else "normal", color=UP if food else INK)
        say(-3.06, -2.32, "hunger", ha="right")
        say(-3.8, 2.68, "what he senses", weight="bold")
        say(2.5, 1.75, "his moves", ha="center", weight="bold")
        for a, name in enumerate(("go left", "go ahead", "go right")):
            say(right[a, 0], right[a, 1] - 0.38, name, ha="center", weight="bold" if a == m["a"] and not start else "normal", color=GREEN if a == m["a"] and not start else INK, bbox=pad)
        say(0, 0, "24 cells: his picture\nof this moment", ha="center", bbox=pad)
        say(0, -2.34, f"200 cells wired like a fly's;\nonly the strongest {int((fly > 0).sum())} speak", ha="center")
        ax.scatter([-1.62, 0.3], [-2.82, -2.82], s=130, c=[UP, DOWN], zorder=9)
        say(-1.5, -2.82, "pushes up")
        say(0.42, -2.82, "pushes down")
    else:
        say = lambda x, y, t, **k: ax.text(x, y, t, **{"fontsize": 11.5, "color": INK, "va": "center", "family": "DejaVu Sans", "zorder": 9, **k})
        things = {0: "wall", 1: "wall", 2: "food X", 3: "food Y"}
        for r, name in enumerate(("ahead", "ahead right", "right", "behind right", "behind", "behind left", "left", "ahead left")):
            s = x[4 * r:4 * r + 4]
            q = int(np.argmax(s))
            far = round(1 / s[q])
            say(-3.05, 2.2 - 0.56 * r - 0.09, name, ha="right", fontsize=11.5)
            say(-3.05, 2.2 - 0.56 * r - 0.25, f"{things[q]}, {far} step{'s' if far > 1 else ''} away", ha="right", fontsize=9.5, color=SOFT)
        say(-3.05, -2.32, "his hunger", ha="right")
        say(-3.05, -2.48, "how it just changed", ha="right", fontsize=9.5, color=SOFT)
        say(2.72, -2.5, "Not drawn: the part that imagines\n3 steps ahead and makes the choice.", ha="center", fontsize=9.5, color=SOFT)
        say(0, 2.88, "Bob's brain at one moment", ha="center", fontsize=21, weight="bold")
        say(0, 2.62, f"Bob number {seed}, step {m['step'] + 1:,} of his life at home, just before he eats the good food ({'XY'[m['good']]})", ha="center", fontsize=12.5, color=SOFT)
        say(-3.7, 2.5, "What he senses", fontsize=13, weight="bold")
        say(2.72, 1.72, "His three moves", ha="center", fontsize=13, weight="bold")
        pad = dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85)
        for a, name in enumerate(("turn left and step", "step ahead", "turn right and step")):
            say(2.72, right[a, 1] - 0.29, name, ha="center", weight="bold" if a == m["a"] else "normal", bbox=pad)
            say(2.72, right[a, 1] - 0.45, f"he expects hunger {want[a]:+.2f}".replace("-", "\u2212"), ha="center", fontsize=10.5, color=SOFT, bbox=pad)
        say(2.72, right[m["a"], 1] + 0.3, "he chose this", ha="center", fontsize=11.5, color=GREEN, weight="bold")
        say(2.72, -1.82, f"What really happened: hunger {m['did']:+.3f}".replace("-", "\u2212"), ha="center", fontsize=10.5)
        box = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.88)
        say(0, 0, "his picture of the moment\n24 cells, wired to each other", ha="center", fontsize=11.5, bbox=box)
        say(0, -2.24, f"the fly's cells: 200, and only the strongest {int((fly > 0).sum())} speak", ha="center", fontsize=12)
        ax.scatter([-1.52, 0.42], [-2.5, -2.5], s=80, c=[UP, DOWN], zorder=9)
        say(-1.44, -2.5, "blue: adds (cells: above zero)", fontsize=10.5, color=SOFT)
        say(0.5, -2.5, "orange: takes away (below zero)", fontsize=10.5, color=SOFT)
        say(-3.7, 2.96, "Real wires, real numbers. The names\nare for us: Bob only gets the numbers.", fontsize=9.5, color=SOFT, va="top")
    fig.savefig(out, facecolor=paper)
    if start:
        from matplotlib.colors import to_hex
        dots = lambda q, size, colour: [[*xy, size, k] for xy, k in zip(px(q).tolist(), colour)]
        play["cells"] = dots(ring, 430, [to_hex(k) for k in cell])
        play["fly cells"] = dots(outer[fly > 0], 95, [UP] * int((fly > 0).sum()))
        play["senses"] = dots(left[x != 0], 95, [to_hex(k) for k in MAP((v[x != 0] + 1) / 2)])
        play["moves"] = dots(right, 1500, ["#ffffff" if k != m["a"] else GREEN for k in range(3)])
        (HERE / f"bob_brain_{seed}_play.json").write_text(json.dumps(play, separators=(",", ":")), encoding="utf-8")
        print({k: len(q["lines"]) if isinstance(q, dict) else len(q) for k, q in play.items()})
    print("step", m["step"], "chose", m["a"], "expects", want.round(3), "really", round(m["did"], 3), "speak", int((fly > 0).sum()), "senses", np.nonzero(x)[0], "wires drawn (not zero):", {"senses-picture": inp.size, "picture-picture": U.size - 24, "picture-fly": int((W != 0).sum()), "to the moves": toward.size})


if __name__ == "__main__":
    web = "web" in sys.argv
    start = web and "start" in sys.argv
    draw(int(sys.argv[1]), HERE / f"bob_brain_{sys.argv[1]}{'_web' if web else ''}{'_start' if start else ''}.png", web, start)
