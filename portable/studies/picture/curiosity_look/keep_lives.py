"""Practice: lives of the chosen form ("near") on a check land, all their moments kept, and every 100 steps what his curiosity would pull."""
import sys, os, pickle; sys.path.insert(0, "D:/mindlab/portable/studies/picture")
import numpy as np, far as F
s = int(sys.argv[1]); keep = []
class Log(F.Far):
    def learn(self, before, a, after):
        super().learn(before, a, after)
        if not hasattr(self, "T"): self.T = {}; keep.append(self)
        if self.n % 100 == 0: self.T[self.n] = self.pulls()
F.Far = Log
r = F.live("near", s)
out = [dict(S=p.S[:p.n], P=p.P[:p.n], A=p.A[:p.n], N=p.N[:p.n], Reg=p.Reg[:p.n], T=p.T, D=p.D[:p.n]) for p in keep if p.n >= 1200]
pickle.dump((out, F.unseen(s)), open(os.environ["TEMP"] + f"/log_{s}.pkl", "wb")); print(s, len(out), [len(o["S"]) for o in out], round(r["seconds"]), "s", flush=True)
