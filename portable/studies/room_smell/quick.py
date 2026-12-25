"""One old Bob who is not in this look (4100) in every arm, with short marks, to see that everything runs. Its files are taken away again.   python quick.py"""
import json
import time
import smell_look as Q
if __name__ == "__main__":
    t = time.time()
    Q.OUT.mkdir(parents=True, exist_ok=True)
    Q.MARKS = {"room": (300, 600), "food": (300, 600)}
    for p in Q.ARMS:
        for a in Q.ARMS[p]:
            Q.life(p, a, 4100)
            f = Q.OUT / f"{p}_{a.replace(' ', '_')}_4100.json"
            o = json.loads(f.read_text())
            print(p, a, len(o["exams"]), "exams,", len(o["lived"]), "parts")
            f.unlink()
    print(round(time.time() - t), "seconds")
