"""Four whole lives with Bob 4047, who is not in look 24, only to see that they run; the results are thrown away.   python try_look.py"""
import json
import time
import settle_look as L

if __name__ == "__main__":
    L.OUT.mkdir(parents=True, exist_ok=True)
    for w, r in (("fair, settle", "strange"), ("told, settle", "strange"), ("fair, settle", "turned"), ("random", "moves")):
        t, p = time.time(), L.file(w, r, 4047)
        L.life(w, r, 4047)
        o = json.loads(p.read_text())
        p.unlink()
        print(w, r, f"{time.time() - t:.0f}s", len(o["exams"]), "exams,", len(o["lived"]), "stretches", flush=True)
