"""The laws of the stone room, checked without any Bob (stone_room_v1.md, "Checks")."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import stone_room as R, numpy as np, json
from types import SimpleNamespace
# 1 alone never, with a stone at the second push, useless never
for room, pouch in (("helps",-1),("helps",R.STONE),("useless",R.STONE)):
    l=R.Room(5,room); b=l.me; at=next(p for p in l.trees if all(R.inside((p[0]+d[0],p[1]+d[1])) for d in R.GO))
    l.trees[at][0]=0; k=1; b.at=(at[0]-R.GO[k][0],at[1]-R.GO[k][1]); b.heading=k; b.pouch=pouch; h=b.hunger; n=0
    while not l.burst and n<60: l.step([1]); n+=1
    print(room,"stone" if pouch>0 else "empty","burst" if l.burst else "closed","after",n,"steps; hunger a step",round((b.hunger-h)/n,5))
# 2 stones are never lost or doubled, over a random life with deaths; given = the moments told
for i in range(3):
    d=np.random.default_rng(i); l=R.Room(990300+i,"helps"); n0=len(l.loose); new=np.random.default_rng([i,5]); ok=True; dead=0
    for t in range(6000):
        o=l.step([int(d.integers(4))])[0]
        if o.done: dead+=1; l.new_body(new)
        ok&= len(l.loose)+(l.me.pouch==R.STONE)==n0 and not (l.loose & set(l.trees))
    print("stones kept:",ok,"stones",n0,"trees",len(l.trees),"bodies",dead+1)
# 3 given bursts exactly when told
tw=R.live("random","helps",990300,1500,500,walker=lambda b,d:R.steer(b,d,True))
own=sorted(R.Room(990300,"given").trees); l=R.Room(990300,"given",[(t,own.index(tuple(at))) for t,*at in tw["burst"]]); d=np.random.default_rng(1); new=np.random.default_rng(2)
for t in range(1500):
    if l.step([int(d.integers(4))])[0].done: l.new_body(new)
print("given bursts at the moments told:", l.burst==tw["burst"], len(tw["burst"]))
# 4 without stones the room is shell.py's own land, step by step
class Old(R.Room):
    pass
def run(cls):
    l=R.Room(990301,"helps"); l.loose=set()
    if cls: l.me.__class__=cls
    d=np.random.default_rng(3); out=[]
    for t in range(400):
        o=l.step([int(d.integers(4))])
        out.append((o[0].senses.tolist(),float(o[0].needs[0])))
        if o[0].done: break
    return out
print("no stones, the land of shell.py:", run(None)==run(R.H.Body))
