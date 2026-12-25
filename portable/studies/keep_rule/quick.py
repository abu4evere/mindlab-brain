"""One old Bob who is not in this look (4100, used before) in every way and road, to see that everything runs; its files are taken away again.   python quick.py"""
import json
import time
from concurrent.futures import ProcessPoolExecutor
import keep_look as Q
if __name__ == "__main__":
    t, jobs = time.time(), [(w, r, 4100) for w in Q.WAYS for r in ("moves", "turned")]
    Q.OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(Q.life, *zip(*jobs)))
    for w, r, s in jobs:
        p = Q.OUT / f"{w}_{r}_{s}.json"
        o = json.loads(p.read_text())
        print(w, r, "all there" if w == "random" or set(Q.NAMES[r]) <= set(o) else set(Q.NAMES[r]) - set(o), "notes", len(o.get("notes", [])))
        p.unlink()
    print(round(time.time() - t), "seconds")
