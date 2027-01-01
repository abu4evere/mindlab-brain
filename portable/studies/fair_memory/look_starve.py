"""A look, no test: who is in charge while the new memory starves in Button World, and may he learn? The same lives are lived again (same Bob, same dice) and only watched;
each must give the very same deaths as before. Who = the brain whose wish is followed: bank (kept or only brain), steady scout, fast scout. learns = that brain may learn now.
  python look_starve.py run ARM WORKERS | show ARM"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import fair
import numpy as np

OUT = fair.ROOT / "portable/output/fair_memory_look"
WORLD = os.environ.get("WORLD", "buttons")  # the food worlds too, added 1 January 2027 after Button World was seen
PRE = "" if WORLD == "buttons" else WORLD + "_"


def one(x):
    arm, bob = x
    log, real = [], fair.make_bob

    def make(arm_, w, b):
        him = real(arm_, w, b)
        act = him.act

        def watched(obs, phase_char="H"):
            a = act(obs, phase_char=phase_char)
            k = len(him.bank)
            pi = np.asarray(him.pi_route, float)
            top = int(np.argmax(pi[:k]))
            scout = him.steady_scout is not None and (float(pi[:k].sum()) < .40 or him._jensen_handover())
            who = 0 if not scout else 2 if him._fast_ready() and pi[-1] > pi[k] else 1
            log.append((who, int(him.bank[top].learning) if who == 0 else 1, top if who == 0 else -1, k, int(a), int(him.info_count)))
            return a
        him.act = watched
        return him
    fair.make_bob = make
    r = fair.live(WORLD, arm, bob)
    old = json.loads((fair.OUT / WORLD / arm / f"{bob}.json").read_text())
    same = [list(d) for d in r["deaths"]] == old["deaths"] and len(r["bites"]) == len(old["bites"])
    L, lives, born = np.array(log), [], 0
    for end, part, length, starved in r["deaths"]:
        g = L[born:end + 1]
        who = g[:, 0] * 10 + g[:, 2] + 1
        lives.append(dict(part=int(part), length=int(length), starved=int(starved), bank=float((g[:, 0] == 0).mean()), steady=float((g[:, 0] == 1).mean()), fast=float((g[:, 0] == 2).mean()),
                          learns=float(g[:, 1].mean()), changes=int((np.diff(who) != 0).sum()), brains=int(g[-1, 3]), moves=int(len(np.unique(g[:, 4]))),
                          most=float(np.bincount(g[:, 4]).max() / len(g)), felt=int(g[-1, 5] - g[0, 5]), first=[float((g[:210, 0] == 0).mean()), float(g[:210, 1].mean())]))
        born = end + 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{PRE}{arm}_{bob}.json").write_text(json.dumps(dict(same=same, lives=lives)))
    return bob, same


def show(arm):
    rows = [(b, d) for b in fair.BOBS for d in json.loads((OUT / f"{PRE}{arm}_{b}.json").read_text())["lives"]]
    print(WORLD, arm, "the same lives as before:", sum(json.loads((OUT / f"{PRE}{arm}_{b}.json").read_text())["same"] for b in fair.BOBS), "of 24")
    later = [(b, d) for b, d in rows if d["part"] >= 1]
    for name, g in () if PRE else (("never ate (210 steps)", [d for _, d in later if d["starved"] and d["length"] == 210]), ("starved later", [d for _, d in later if d["starved"] and d["length"] > 210]),
                    ("lived on", [d for _, d in later if not d["starved"]])):
        m = lambda k: np.mean([d[k] for d in g]).round(2)  # noqa: E731
        print(f"{name:22} {len(g):3} lives | in charge: kept brain {m('bank')} steady scout {m('steady')} fast scout {m('fast')} | in charge AND may learn {m('learns')} | changes of brain a life {m('changes')} "
              f"| different moves {m('moves')} share of the commonest {m('most')} | things felt {m('felt')} | first 210 steps: kept brain {np.mean([d['first'][0] for d in g]).round(2)} may learn {np.mean([d['first'][1] for d in g]).round(2)}")
    for lo, hi in ((0, .1), (.1, .9), (.9, 1.01)):
        g = [d for _, d in later if lo <= d["first"][1] < hi]
        print(f"lives whose brain in charge may learn in {lo:.0%} to {min(hi, 1):.0%} of the first 210 steps: {len(g)}, starved {sum(d['starved'] for d in g)}, never ate {sum(d['starved'] and d['length'] == 210 for d in g)}")
    print("steps in which the brain in charge may not learn:", f"{1 - sum(d['learns'] * d['length'] for _, d in later) / sum(d['length'] for _, d in later):.1%}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        with ProcessPoolExecutor(int(sys.argv[3])) as ex:
            for b, s in ex.map(one, [(sys.argv[2], b) for b in fair.BOBS]):
                print(b, "same" if s else "NOT THE SAME", flush=True)
        show(sys.argv[2])
    else:
        show(sys.argv[2])
