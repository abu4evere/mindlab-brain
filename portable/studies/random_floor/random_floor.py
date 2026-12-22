"""Floor check: uniformly random moves on the same lands as finished studies (no learning, no Bob)."""
import sys, json, numpy as np
what = sys.argv[1]
if what == "snake3d":
    sys.path.insert(0, "D:/mindlab-snake3d")
    from portable.worlds.snake3d import Snake3DWorld
else:
    sys.path.insert(0, "D:/mindlab")
    from portable.worlds.snake import SnakeWorld
    from portable.worlds.buttons import ButtonWorld
out = {}
if what == "buttons":                      # Candidate B frozen check: seeds 300..459, life seeds s*1000+k
    surv, meals, felt = [], [], []
    for s in range(300, 460):
        w = ButtonWorld(); r = np.random.default_rng([s, 9]); S, M, F = [], [], []
        for k in range(5):
            o = w.reset(s * 1000 + k); m = 0; f = 0.0; n = 0; acts = r.integers(0, w.n_actions, w.life)
            for a in acts:
                h = float(o.needs[0]); o = w.step(int(a)); h2 = float(o.needs[0]); m += h2 < h or (h2 == h == 0.0 and False); f += h2 * h2; n += 1
                if o.done: break
            S.append(n == w.life and h2 < 1 - 1e-9); M.append(m); F.append(f / n)
        surv.append(np.mean(S)); meals.append(np.mean(M)); felt.append(np.mean(F))
    out = {"survival": np.mean(surv), "meals_lower_bound": np.mean(meals), "felt": np.mean(felt)}
elif what == "snake":                      # Candidate B validation: seeds 200..215, lives 51..80
    A, T, D_ = [], [], []
    for s in range(200, 216):
        w = SnakeWorld(life=600); r = np.random.default_rng([s, 9]); a_, t_ = [], []
        for k in range(50, 80):
            o = w.reset(s * 100 + k); n = 0
            while not o.done: o = w.step(int(r.integers(3))); n += 1
            a_.append(w.apples_eaten); t_.append(n)
        A.append(np.mean(a_)); T.append(np.mean(t_))
    out = {"apples": np.mean(A), "steps": np.mean(T)}
else:                                      # 3D main study: seeds 600..647, 120 lives, reach of an initial apple
    for bt in ("same_layer", "cross_layer"):
        R, A = [], []
        for s in range(600, 648):
            w = Snake3DWorld(board_type=bt, life=600); r = np.random.default_rng([s, 9]); x, y = [], []
            for k in range(120):
                o = w.reset(s * 1000 + k)
                while not o.done: o = w.step(int(r.integers(w.n_actions)))
                y.append(w.apples_eaten); x.append(w.apples_eaten > 0)
            R.append(np.mean(x)); A.append(np.mean(y))
        out[bt] = {"reached_any_apple": np.mean(R), "apples": np.mean(A)}
print(what, json.dumps(out, default=float))
