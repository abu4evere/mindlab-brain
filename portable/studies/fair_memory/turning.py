"""How much of the rule turns over (design/turning_rules_v1.md): four foods, two good, two rules in turn; the second rule is the same, half turned or all turned. Nothing else differs.
  python turning.py check | run WORKERS"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fair
import numpy as np
import unseen

OUT, BOBS = fair.ROOT / "portable/output/turning_rules", range(71_000_096, 71_000_120)
TURN = {"none": [[0, 1], [0, 1]], "half": [[0, 1], [0, 2]], "all": [[0, 1], [2, 3]]}
ARMS = ("today", "big", "bank", "mended", "told")


def throw(x):
    level, bob = x
    return dict(world=level, size=7, kinds=4, each=1, rules=TURN[level], seen=False, plan=[0, 1, 0, 1, 0, 1], ends=np.cumsum(np.random.default_rng([bob, 55]).integers(1500, 2501, 6)).tolist())


unseen.throw = throw


def job(x):
    level, arm, bob = x
    f = OUT / level / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(unseen.live((level, bob), arm, bob), default=int))
    return x


if __name__ == "__main__":
    if sys.argv[1] == "check":  # Bob 71,900,021, never counted: before the first change all levels are one life, after it they part
        R = {v: unseen.live((v, 71_900_021), "bank", 71_900_021, 3200) for v in TURN}
        e = R["none"]["ends"][0]
        cut = lambda v: [b for b in R[v]["bites"] if b[0] < e]  # noqa: E731
        assert cut("none") == cut("half") == cut("all") and R["none"]["bites"] != R["all"]["bites"]
        print("one life until the first change at", e)
    if sys.argv[1] == "run":
        todo = [(v, a, b) for b in BOBS for v in TURN for a in ARMS if not (OUT / v / a / f"{b}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in todo]):
                n += 1
                print(time.strftime("%H:%M"), n, "of", len(todo), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
