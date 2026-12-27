"""Look 47: look 46 came out OPEN. Seen there, afterwards: the part of the guess that is about his own hunger pointed the right way in all four worlds (smells +6.1, eyes -4.1, both clear; Snake -1.8 [-3.4, 0.2], Button World -1.2 [-2.3, 0.0], both just not clear). The guess about the next senses did not (Snake +0.5, Button World +0.2).
That is the creator's point: how he feels helps to decide which sense to trust. But it was picked after the result, so it has to show it again with OTHER Bobs, and this is the last try for this judge.
  python look47.py run 6
  python look47.py show
48 other old Bobs (4000-4047), the same four worlds, the same little guessers, the same lives of 6,000 steps, steps 1,001 to 6,000. The only judge: the share explained of the change of his hunger, taken apart minus plain.
THE RULE (95% intervals over the 48 Bobs, only these 48):
  HUNGER CAN JUDGE   if it is above 0 with smells and below 0 in Snake, in Button World and with eyes, each with its whole interval.
  IT CANNOT          if in one or more of the four it is on the wrong side with its whole interval.
  TOO WEAK           else: in some world his hunger does not tell the two apart. Then it is not built. No third try.
GUESSES (26 Dec, 23:34, before the first of these lives): can judge 55%, cannot 2%, too weak 43%."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L  # first: it sets the threads
import look46 as M

OUT, SEEDS = L.OUT.with_name("worm_look_hunger"), range(4000, 4048)
file = lambda name, seed: OUT / f"{name.replace(' ', '_')}_{seed}.json"


def one(name, seed):
    w, rows, _ = M.tape(name, seed, M.STEPS)                                # from here to E: line by line as in look 46
    S2 = np.array([x.senses for *_, x in rows])
    dn = np.array([x.needs[0] - o.needs[0] for _, o, _, x in rows])[:, None]
    move, need = np.eye(w.n_actions)[[a for _, _, a, _ in rows]], np.array([o.needs[0] for _, o, _, _ in rows])[:, None]
    live = S2.std(0) > 1e-9
    senses, hunger = ((S2 - S2.mean(0)) / np.maximum(S2.std(0), 1e-9))[:, live], (dn - dn.mean()) / dn.std()
    V, out = {"plain": [(o.senses, x.senses) for _, o, _, x in rows], "taken apart": M.seen(rows, w.n_senses)}, {}
    for v, pairs in V.items():
        E = M.little(np.hstack([np.array([p[0] for p in pairs]), move, need]), np.hstack([senses, hunger]), np.random.default_rng([seed, 45]))
        out[v] = {"his hunger": M.explained(E[:, -1:], hunger), "the next senses": M.explained(E[:, :-1], senses)}
    return out


def save(name, seed):
    p = file(name, seed)
    p.with_suffix(".part").write_text(json.dumps(one(name, seed)))
    p.with_suffix(".part").replace(p)


def show():
    I, side = np.random.default_rng(0).integers(len(SEEDS), size=(10_000, len(SEEDS))), {}
    print("48 other old Bobs; share explained, 100 = every guess right, 0 = always guessing the average; taken apart minus plain, 95% interval")
    for what in ("his hunger", "the next senses"):
        print(what + ("" if what == "his hunger" else " (told, does not decide)"))
        for name in M.WORLDS:
            D = [json.loads(file(name, s).read_text()) for s in SEEDS]
            p, t = (100 * np.array([d[v][what] for d in D]) for v in M.VIEWS)
            lo, hi = np.percentile((t - p)[I].mean(1), [2.5, 97.5])
            s = 1 if lo > 0 else -1 if hi < 0 else 0
            print(f"   {name:14s}plain {p.mean():6.1f}   taken apart {t.mean():6.1f}   {L.interval(t - p):26s}{('not clear', 'taken apart guesses better', 'plain guesses better')[s]:28s}helps him: {'taken apart' if M.HELPS[name] > 0 else 'plain':13s}right for {100 * np.mean((t - p) * M.HELPS[name] > 0):.0f}% of the Bobs")
            if what == "his hunger":
                side[name] = s * M.HELPS[name]
    print("HUNGER", "CANNOT JUDGE" if min(side.values()) < 0 else "CAN JUDGE" if min(side.values()) > 0 else "IS TOO WEAK", side)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(n, s) for s in SEEDS for n in M.WORLDS if not file(n, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(save, *j) for j in jobs]), 1):
                f.result()
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show()
