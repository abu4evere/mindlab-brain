"""Looked at after the lines (no line of the plan): how often he died in the last and in the first 5,000 moments of school, from the lives as they are written in whole_memory's files."""
import json

import numpy as np

import old_moments as M


def ends(arm, i):
    s = M.before(arm, i)["school"]
    at = np.cumsum([x[0] for x in s])
    dead = np.array([x[2] not in ("clock", "full") for x in s])
    n = at[-1]
    apples = np.array([x[1] for x in s], float)
    return [(dead & (at > n - 5_000)).sum(), (dead & (at <= 5_000)).sum(), dead.sum(), apples[:10].mean(), apples[30:].mean()]


for arm in ("now", "long"):
    x = np.array([ends(arm, i) for i in M.who(arm)], float)
    all_ = np.array([ends(arm, i) for i in M.W.SNAKE[1]], float)
    print(arm, f"{len(x)} Bobs with {M.ENOUGH:,} or more: deaths in the last 5,000 {x[:, 0].mean():.1f}, in the first 5,000 {x[:, 1].mean():.1f}, in all {x[:, 2].mean():.1f}; apples a life in lives 1 to 10 {x[:, 3].mean():.1f}, 31 to 40 {x[:, 4].mean():.1f} | all 96: lives 1 to 10 {all_[:, 3].mean():.1f}, 31 to 40 {all_[:, 4].mean():.1f}")
a, b = [np.array([ends(w, i) for i in M.W.SNAKE[1]], float) for w in ("long", "now")]
for k, name in ((0, "deaths in the last 5,000"), (3, "apples, lives 1 to 10"), (4, "apples, lives 31 to 40")):
    d = a[:, k] - b[:, k]
    print(f"long minus now, 96 Bobs, {name}: {d.mean():+.2f} [{d.mean() - 1.985 * d.std(ddof=1) / 96 ** .5:+.2f}, {d.mean() + 1.985 * d.std(ddof=1) / 96 ** .5:+.2f}]")
R = {arm: [json.loads(M.place(arm, i).read_text())["exam"] for i in M.who(arm)] for arm in ("now", "long")}
for arm, r in R.items():
    d = [np.mean(q["all"]) - np.mean(q["last"]) for q in r]
    print(arm, "all better than last in", sum(v > 0 for v in d), "worse in", sum(v < 0 for v in d), "of", len(d))
