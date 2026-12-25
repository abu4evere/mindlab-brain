"""Look 29 (25 Dec 2026): is his home spoiled in the short time before he notices that he has moved?
  python before_look.py run [workers]
  python before_look.py show
Looks 28 and 28b: 80 at home before he moved, about 60 after 2,000 steps away, then only a slow sinking, also when nothing may touch the home rule later. So most of the loss comes at once. My suspect: until he notices (about 70 steps in the middle Bob, sometimes 1,000) he still
uses the home rule in the new house, and every step there teaches it the new house. When he notices, those moments are given to the new rule, but what they did to the home rule is not undone.
48 NEW Bobs (4288-4335), used in no study and no look before; the creator said yes on 25 Dec. The Bob is look 25's best ("alone, clear"), nothing in him is changed. 3,000 steps at home, 2,000 in the other house (other walls, other rule), 1,000 at home again.
"Noticed" = the first step after the move after which he uses another rule than the one he used at the door.
as he is                    nobody helps him
rule put back               MARK, help from outside: in the moment he notices, WE put the wires of his home rule back as they were at the door (with what the optimiser knew). Once, then never again
rule and senses put back    MARK: the same, and also the wires of his senses part
stayed                      his twin, who never left
random                      random moves
Exams at home (100 = always the good food first, 0 = by chance): before he moved; in the moment he noticed; after 2,000 steps away. In the last two the first Bob ("as he is") also takes the exam with parts exchanged, only for the exam: with his home rule of the door, with his senses of the door, with both, with both and the head of the door.
THE RULE (written before the first life of these Bobs; X = exam at home after 2,000 steps away)
  YES, the harm is done before he notices:   X(rule put back) - X(as he is) is above 0 with its whole 95% interval, and at least half of what he lost, X(as he is) against his own exam before he moved.
  PARTLY:   above 0 with its whole interval, but less than half of the loss.
  NOT SHOWN:   anything else.
  All 48 count, also a Bob who never notices (then nothing is put back). No second try, no other Bobs.
GUESSES
  He notices after 75 steps (the middle Bob); 1 to 4 of 48 never do.
  Exam: before 80, the moment he noticed 62, after 2,000 steps 61; with the home rule of the door 75, with both 78.
  After 2,000 steps: rule put back 70, rule and senses 74, twin 80. YES 50%, PARTLY 25%, NOT SHOWN 25%.
  Hunger, first 1,000 steps home again: as he is 18, rule put back 16, twin 11, random 40."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import before as N

K, H = N.K, N.H
OUT, SEEDS = N.HERE.parents[1] / "output" / "before_notice", range(4288, 4336)
WAYS = ("as he is", "rule put back", "rule and senses put back", "stayed", "random")
SWAPS = ("home rule of the door", "senses of the door", "both", "both and the head of the door")


def file(way, seed):
    return OUT / f"{way.replace(' ', '_')}_{seed}.json"


def born(way, seed):
    if way != "random":
        return N.bob(seed)
    L = K.M.X.Life(seed, "random")
    look, good = L.houses[0]
    L.houses = (*L.houses, (look, 1 - good))
    return L


def life(way, seed, away=2_000):
    p = file(way, seed)
    if p.exists():
        return
    L, ex, lived, noticed = born(way, seed), {}, {}, [-1, -1]
    house, what = (K.HOME, 0) if way == "stayed" else (K.MOVED, 1)
    keep = lambda name, a: lived.__setitem__(name, [100 * a[:, 0].mean(), a[:, 1].sum(), a[:, 2].sum(), a[:, 3].sum()])
    L.go((K.HOME,), 0, 2_000)
    keep("home, last 1,000 before", L.go((K.HOME,), 0, 1_000))
    if way == "random":
        keep("away", L.go((house,), what, away))
        keep("home again", L.go((K.HOME,), 0, 1_000))
        return save(p, ex, lived, {})
    ex["before"] = L.test_in(K.HOME).tolist()
    r0 = int(L.now()[0])
    rule, senses, head = N.read(L, r0), N.read_senses(L), {q: v.copy() for q, v in L.day()[0].items() if q in ("h", "h_slow")}

    def exams(when):
        ex[when] = L.test_in(K.HOME).tolist()
        if way != "as he is":
            return
        mine, seen, day = N.read(L, r0), N.read_senses(L), L.day
        for name in SWAPS:                                                    # the parts are lent for the exam and given back
            if name != SWAPS[1]:
                N.write(L, r0, rule)
            if name != SWAPS[0]:
                N.write_senses(L, senses)
            if name == SWAPS[3]:
                now = day()
                L.day = lambda: (now[0] | head, now[1])
            ex[f"{when}, {name}"] = L.test_in(K.HOME).tolist()
            L.day = day
            N.write(L, r0, mine), N.write_senses(L, seen)
        assert np.array_equal(N.read(L, r0), mine)
    learn, n = L.ag.learn, [0]

    def watch(*a):
        learn(*a)
        n[0] += 1
        if noticed[0] < 0 and int(L.now()[0]) != r0:
            noticed[:] = n[0], int(L.now()[0])
            if way != "stayed":
                exams("noticed")
            if "put back" in way:
                N.write(L, r0, rule)
                if "senses" in way:
                    N.write_senses(L, senses)
    L.ag.learn = watch
    keep("away", L.go((house,), what, away))
    L.ag.learn = learn
    exams(f"{away:,} away")
    keep("home again", L.go((K.HOME,), 0, 1_000))
    save(p, ex, lived, {"noticed": noticed, "door rule": r0, "notes": L.notes().tolist()})


def save(p, ex, lived, more):
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "lived": lived} | more))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, s) for s in SEEDS for w in WAYS if not file(w, s).exists()], time.time()
    print(time.strftime("%H:%M:%S"), len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 40 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), flush=True)
    print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)


def show():
    ok = lambda x: H.show(H.interval(np.asarray(x, float)))
    D = {w: [json.loads(file(w, s).read_text()) for s in SEEDS] for w in WAYS}
    bal = lambda d, n: (lambda b: 100 * ((b == 1).mean() - (b == 0).mean()))(np.array(d["exams"][n])[:, 0])
    X = {w: np.array([bal(d, "2,000 away") for d in D[w]]) for w in WAYS[:4]}
    B = {w: np.array([bal(d, "before") for d in D[w]]) for w in WAYS[:4]}
    assert all(np.array_equal(B[w], B["as he is"]) for w in B), "the same Bobs until the door"
    print("EXAM AT HOME, 48 new Bobs   before", ok(B["as he is"]))
    for w in X:
        print(f"   2,000 away, {w:28s}{ok(X[w]):22s}minus as he is {ok(X[w] - X['as he is'])}")
    lost, gain = B["as he is"] - X["as he is"], X["rule put back"] - X["as he is"]
    lo = H.interval(gain)[1]
    print(f"   lost {ok(lost)}; given back by putting the rule back {ok(gain)}, {100 * gain.mean() / lost.mean():.0f}% of the loss")
    print("THE RULE SAYS:", "NOT SHOWN" if lo <= 0 or lost.mean() <= 0 else "YES" if gain.mean() >= lost.mean() / 2 else "PARTLY")
    d = D["as he is"]
    t = np.array([q["noticed"][0] for q in d])
    who = np.flatnonzero(t > 0)
    print(f"\nnoticed after (middle Bob) {np.median(t[who]):.0f} steps, a quarter before {np.percentile(t[who], 25):.0f}, a quarter after {np.percentile(t[who], 75):.0f}, longest {t.max()}; never in 2,000 steps: {(t < 0).sum()}; the rule at the door was not his first: {sum(q['door rule'] != 0 for q in d)}")
    print(f"the {len(who)} who noticed:   before {ok(B['as he is'][who])}")
    for when in ("noticed", "2,000 away"):
        own = np.array([bal(d[i], when) for i in who])
        right = np.array([np.mean(np.array(d[i]["exams"][when])[:, 2] == d[i]["door rule"]) for i in who])
        print(f"   {when:14s}{'as he is':32s}{ok(own):22s}his home rule speaks in {100 * right.mean():.0f}% of the rooms")
        for s in SWAPS:
            y = np.array([bal(d[i], f"{when}, {s}") for i in who])
            print(f"   {'':14s}{s:32s}{ok(y):22s}minus as he is {ok(y - own)}")
    own = np.array([bal(d[i], "noticed") for i in who])
    rank = lambda x: np.argsort(np.argsort(x))
    print(f"   lost until he noticed {ok(B['as he is'][who] - own)}, lost after that until 2,000 {ok(own - X['as he is'][who])}; does he lose more the later he notices? rank correlation {np.corrcoef(rank(t[who]), rank(B['as he is'][who] - own))[0, 1]:.2f}")
    print("\nIN HIS LIFE")
    for n in ("home, last 1,000 before", "away", "home again"):
        for i, q in ((0, "hunger"), (1, "deaths")):
            print(f"   {q + ', ' + n:34s}" + "".join(f"{w}: {ok([x['lived'][n][i] for x in D[w]]):22s}" for w in WAYS))


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
