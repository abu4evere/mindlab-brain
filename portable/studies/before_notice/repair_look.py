"""Look 29c (25 Dec 2026): how can both be true?
  python repair_look.py run [workers]
  python repair_look.py show
Look 29b: when he notices that he has moved, the wires of his home rule are already harmed (9 points). Look 29: putting them back in that moment leaves him no better off after 2,000 steps.
My idea: the harm is repaired by himself, and what is put back is worn down again. While he is away he goes on reliving old days at home, and they teach the home rule. So after a while it stands where these old days pull it, wherever it began. Then it does not matter where it stood when he noticed.
If that is so, the difference must stay when the home rule RESTS (old days no longer teach it while he is away; the switch of look 28b).
Four ways, 48 OLD Bobs (4192-4239; used before for the turned rule in look 26, never for a move of this kind with these exams). 3,000 steps at home, then 2,000 in the other house, nothing else:
  as he is               reliving goes on
  put back               in the moment he notices WE put the wires of the home rule AND of his senses back as they were at the door (help from outside, a mark)
  as he is, rests        the home rule rests while he does not use it
  put back, rests        both
Exams at home, always the fair one of look 29b: he begins every room with the home rule and with the head he had at the door, so only what the wires know is measured. In the moment he noticed (after the putting back), and 100, 300, 1,000 and 2,000 steps later.
Built-in checks: in "put back" the exam in the moment he notices must be the exam at the door (all of the door is there); in "put back, rests" it must stay the same as long as he does not use the home rule again.
WHAT WOULD SPEAK FOR MY IDEA, written before the first life (d = put back minus as he is, within the same Bob):
  (1) d is above 0 in the moment he notices (whole 95% interval), and (2) with reliving, d shrinks from there to 2,000 steps later (whole interval of the change below 0), and (3) at rest d stays: d(rests) at the end above 0 with its whole interval.
  All three: "shown on old Bobs". (1) and (2) without (3), or less: said as it is, not shown. No second try.
GUESSES: door 80. As he is: 71 when he notices, 74 at the end. Put back: 80, 74 at the end. As he is, rests: 71, 71. Put back, rests: 80, 78. All three hold: 45%."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import before as N
from left_look import exam

K, H = N.K, N.H
OUT, SEEDS, AWAY, LATER = N.HERE.parents[1] / "output" / "repair", range(4192, 4240), 2_000, (100, 300, 1_000, 2_000)
WAYS = ("as he is", "put back", "as he is, rests", "put back, rests")
WHEN = ("noticed", *(f"{t:,} later" for t in LATER))


def file(way, seed):
    return OUT / f"{way.replace(', ', '_').replace(' ', '_')}_{seed}.json"


def life(j):
    way, seed = j
    p = file(way, seed)
    if p.exists():
        return
    L = N.bob(seed)
    L.go((K.HOME,), 0, 2_000), L.go((K.HOME,), 0, 1_000)
    r0, day = int(L.now()[0]), L.day()
    rule, senses, ex, noticed, used = N.read(L, r0), N.read_senses(L), {"door": exam(L)}, [-1], [0]
    if "rests" in way:
        L.L.pb_rest(1)                                                        # from the door on: until then he has lived the same life as the others
    learn, n = L.ag.learn, [0]

    def watch(*a):
        learn(*a)
        n[0] += 1
        now = int(L.now()[0])
        if noticed[0] < 0 and now != r0:
            noticed[0] = n[0]
            if "put back" in way:
                N.write(L, r0, rule), N.write_senses(L, senses)
            ex["noticed"] = exam(L, r0, day)
        elif noticed[0] > 0:
            used[0] += now == r0
            if n[0] - noticed[0] in LATER:
                ex[f"{n[0] - noticed[0]:,} later"] = exam(L, r0, day)
                used.append(used[0])
    L.ag.learn = watch
    L.go((K.MOVED,), 1, AWAY)
    while noticed[0] > 0 and n[0] - noticed[0] < LATER[-1]:                   # everyone is seen until 2,000 steps after he noticed
        L.go((K.MOVED,), 1, LATER[-1] - n[0] + noticed[0])
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "noticed": noticed[0], "door rule": r0, "steps with the home rule again": used[1:]}))
    p.with_suffix(".part").replace(p)


def show():
    ok = lambda x: H.show(H.interval(np.asarray(x, float)))
    D = {w: [json.loads(file(w, s).read_text()) for s in SEEDS] for w in WAYS}
    who = [i for i in range(len(SEEDS)) if all(D[w][i]["noticed"] > 0 for w in WAYS)]
    print(len(who), "of 48 old Bobs noticed; noticed after the same steps in all ways:", all(len({D[w][i]["noticed"] for w in WAYS}) == 1 for i in who), "| middle Bob", np.median([D[WAYS[0]][i]["noticed"] for i in who]))
    b = lambda w, n: np.array([(lambda q: 100 * ((q == 1).mean() - (q == 0).mean()))(np.array(D[w][i]["exams"][n])[:, 0]) for i in who])
    print("check: put back = the door, room by room, in", *(f"{w}: {sum(D[w][i]['exams']['noticed'] == D[w][i]['exams']['door'] for i in who)}" for w in WAYS if "put" in w), "of", len(who))
    still = [i for i in who if D["put back, rests"][i]["steps with the home rule again"][-1] == 0]
    print("check: put back, rests, home rule never used again:", len(still), "Bobs, the last exam is still the door in", sum(D["put back, rests"][i]["exams"][WHEN[-1]] == D["put back, rests"][i]["exams"]["door"] for i in still))
    print("steps with the home rule after noticing, of 2,000 (mean):", {w: round(np.mean([D[w][i]["steps with the home rule again"][-1] for i in who])) for w in WAYS})
    print("\nwhat the wires know, exam at home; door", ok(b(WAYS[0], "door")))
    print(f"{'':12s}" + "".join(f"{w:22s}" for w in WAYS) + f"{'d, reliving':22s}{'d, rests':22s}")
    d = lambda n, r: b("put back" + r, n) - b("as he is" + r, n)
    for n in WHEN:
        print(f"{n:12s}" + "".join(f"{ok(b(w, n)):22s}" for w in WAYS) + f"{ok(d(n, '')):22s}{ok(d(n, ', rests')):22s}")
    a, z = WHEN[0], WHEN[-1]
    iv = lambda x: H.interval(np.asarray(x, float))
    one, two, three = iv(d(a, ""))[1] > 0, iv(d(z, "") - d(a, ""))[2] < 0, iv(d(z, ", rests"))[1] > 0
    print("change of d, reliving:", ok(d(z, "") - d(a, "")), "| rests:", ok(d(z, ", rests") - d(a, ", rests")), "| as he is, from noticing to the end:", ok(b(WAYS[0], z) - b(WAYS[0], a)), "| at rest:", ok(b(WAYS[2], z) - b(WAYS[2], a)))
    print("(1) harmed when he notices:", one, "(2) the difference shrinks:", two, "(3) at rest it stays:", three, "->", "SHOWN ON OLD BOBS" if one and two and three else "NOT SHOWN")


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show()
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        t, jobs = time.time(), [(w, s) for s in SEEDS for w in WAYS if not file(w, s).exists()]
        print(time.strftime("%H:%M:%S"), len(jobs), "lives", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6, max_tasks_per_child=1) as ex:
            for i, _ in enumerate(ex.map(life, jobs), 1):
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), flush=True)
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
