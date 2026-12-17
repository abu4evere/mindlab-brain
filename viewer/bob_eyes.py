"""How Bob sees his 2D world: four views of one real land (910003, a test land), drawn after Bob has walked a while.
1 the true world from above (what we see, not Bob); 2 what Bob senses this moment (a 3 x 3 patch from above);
3 Bob's memory map (what he has seen so far; grey = never seen); 4 what a real first-person eye inside a 2D world would
see: a single line (a 1D strip of 61 rays over 120 degrees, things behind others hidden, far things fading into fog).
python bob_eyes.py  ->  bob_eyes.png"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "brain_v2" / "V230"))
import v230  # noqa: E402
from v230 import v229, v228, W  # noqa: E402

N = 15
COL = {"empty": (0.93, 0.92, 0.88), "wall": (0.25, 0.25, 0.28), "food": (0.30, 0.66, 0.30),
       "safe": (0.25, 0.45, 0.85), "poison": (0.85, 0.22, 0.22), "shelter": (0.60, 0.42, 0.25),
       "unseen": (0.62, 0.62, 0.64), "edge": (0.25, 0.25, 0.28), "fog": (0.80, 0.82, 0.86)}


def kind(pw, c):
    x, y = c
    if not (0 <= x < N and 0 <= y < N):
        return "edge"
    if pw.land["walls"][y][x]:
        return "wall"
    if c == pw.shelter:
        return "shelter"
    if pw.food_full(c):
        return "poison" if c in pw.poison_cells else ("safe" if c in pw.safe_cells else "food")
    return "empty"


def walk(pw, steps, rng):
    head = (1, 0)
    for _ in range(steps):
        opts = [(d, mv) for d, mv in enumerate(W.MOVES[:4])
                if 0 <= pw.pos[0] + mv[0] < N and 0 <= pw.pos[1] + mv[1] < N
                and not pw.land["walls"][pw.pos[1] + mv[1]][pw.pos[0] + mv[0]]]
        unseen = [(d, mv) for d, mv in opts if not pw.m_seen[pw.pos[1] + 2 * mv[1] if 0 <= pw.pos[1] + 2 * mv[1] < N else pw.pos[1]][pw.pos[0] + 2 * mv[0] if 0 <= pw.pos[0] + 2 * mv[0] < N else pw.pos[0]]]
        d, mv = (unseen or opts)[rng.integers(len(unseen or opts))]
        pw.step(d)
        head = mv
        if pw.done():
            break
        if _ >= 100:                            # stop at a moment when the 3 x 3 patch shows food and a wall
            ks = {kind(pw, (pw.pos[0] + dx, pw.pos[1] + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            if ("food" in ks or "safe" in ks or "poison" in ks) and ("wall" in ks or "edge" in ks):
                break
    return head


def strip(pw, head, rays=61, fov=120.0, far=10.0):
    ang0 = math.atan2(head[1], head[0])
    out, dist = [], []
    for i in range(rays):
        a = ang0 + math.radians(-fov / 2 + fov * i / (rays - 1))
        x0, y0 = pw.pos[0] + 0.5, pw.pos[1] + 0.5
        hit, d = "fog", far
        r = 0.05
        while r < far:
            c = (int(math.floor(x0 + r * math.cos(a))), int(math.floor(y0 + r * math.sin(a))))
            if c != pw.pos:
                k = kind(pw, c)
                if k != "empty":
                    hit, d = k, r
                    break
            r += 0.05
        base, fog = np.array(COL[hit]), np.array(COL["fog"])
        f = min(1.0, d / far)
        out.append(base * (1 - 0.75 * f) + fog * 0.75 * f)
        dist.append(hit)
    return np.array(out), dist


def grid(pw, fn):
    img = np.zeros((N, N, 3))
    for y in range(N):
        for x in range(N):
            img[y, x] = fn((x, y))
    return img


def main():
    v229.configure("HAZ-S", 1, bumps=False)
    pw = W.World(W.make_land(910003), v228.R3.regrowth())
    head = walk(pw, 600, np.random.default_rng(3))
    true = grid(pw, lambda c: COL[kind(pw, c)])
    mem = grid(pw, lambda c: COL["unseen"] if not pw.m_seen[c[1]][c[0]] else
               (COL["wall"] if pw.m_wall[c[1]][c[0]] else (COL["shelter"] if pw.m_shelter[c[1]][c[0]] else
                (COL["food"] if pw.m_food[c[1]][c[0]] else COL["empty"]))))
    bx, by = pw.pos
    now = np.full((3, 3, 3), 1.0)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            now[dy + 1, dx + 1] = COL[kind(pw, (bx + dx, by + dy))] if 0 <= bx + dx < N and 0 <= by + dy < N else COL["edge"]
    # the eye's direction for view 4: of the four directions, the one that shows the most different things
    best = max(W.MOVES[:4], key=lambda h: (len(set(strip(pw, h)[1])),
                                           sum(k in ("food", "safe", "poison") for k in strip(pw, h)[1])))
    head = best
    line, _ = strip(pw, head)

    fig = plt.figure(figsize=(16, 9.2), facecolor="white")
    gs = fig.add_gridspec(2, 3, height_ratios=[3.2, 1.0], hspace=0.35, wspace=0.18)
    titles = ["1. The true world, seen from above\n(what we see; Bob never sees this)",
              "2. What Bob senses right now\n(a 3 x 3 patch around him, from above)",
              "3. Bob's memory map (grey = never seen; food is just\n'food' to him: what each colour means he must learn)"]
    for i, (img, t) in enumerate(zip([true, None, mem], titles)):
        ax = fig.add_subplot(gs[0, i])
        if i == 1:
            ax.imshow(now, interpolation="nearest")
            ax.plot(1, 1, marker="*", ms=40, color="gold", mec="k")
            ax.set_xticks([]); ax.set_yticks([])
        else:
            ax.imshow(img, interpolation="nearest")
            ax.plot(bx, by, marker="*", ms=18, color="gold", mec="k")
            ax.add_patch(plt.Rectangle((bx - 1.5, by - 1.5), 3, 3, fill=False, ec="gold", lw=2.5))
            if i == 0:
                ax.annotate("", xy=(bx + 1.4 * head[0], by + 1.4 * head[1]), xytext=(bx, by),
                            arrowprops=dict(arrowstyle="->", color="k", lw=2))
            ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(t, fontsize=12)
    ax = fig.add_subplot(gs[1, :])
    ax.imshow(np.repeat(line[None, :, :], 6, axis=0), interpolation="nearest", aspect="auto")
    ax.set_xticks([0, 30, 60]); ax.set_xticklabels(["60 deg to his left", "straight ahead (the arrow in view 1)", "60 deg to his right"])
    ax.set_yticks([])
    ax.set_title("4. What a real eye INSIDE a 2D world would see: just one line. Things behind others are hidden; far "
                 "things fade into fog.\n(Bob does not see like this yet: this is the 'first-person eyes' step on the "
                 "roadmap.)", fontsize=12)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COL[k]) for k in ("wall", "empty", "food", "safe", "poison", "shelter", "unseen")]
    fig.legend(handles, ["wall", "open ground", "ordinary food", "safe food", "poison", "shelter", "not seen yet"],
               loc="upper center", ncol=7, frameon=False, fontsize=11, bbox_to_anchor=(0.5, 0.99))
    fig.text(0.5, 0.005, "Land 910003 (a test land), after Bob walked a while. Gold star = Bob.", ha="center", fontsize=10,
             color="0.35")
    fig.savefig(HERE / "bob_eyes.png", dpi=110, bbox_inches="tight")
    print("saved", HERE / "bob_eyes.png", "Bob at", pw.pos, "heading", head)


if __name__ == "__main__":
    main()
