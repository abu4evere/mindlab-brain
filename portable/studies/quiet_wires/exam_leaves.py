"""An exam = only 'the unfinished lesson of the last few steps is dropped'? Then one blind step with learning off, in an EMPTY room, must give the same later life as the whole exam."""
import sys,copy; sys.path.insert(0,"D:/mindlab/portable/studies/quiet_wires")
import numpy as np, night as N
from night import W,L
from portable.body import Obs
def live(s,how):
    q=N.Worm(s,"soft big long"); a=q.go(W.HOME,2500); g=q.ag
    if how=="exam": q.exam(W.HOME); q.exam(W.AWAY)
    if how=="blind":
        own={k:copy.deepcopy(getattr(g,k)) for k in L.STATE},copy.deepcopy(g.rng.bit_generator.state); g.learning=False
        g.act(Obs(np.zeros(q.w.n_senses),np.zeros(1),False))
        for k,v in own[0].items(): setattr(g,k,v)
        g.rng.bit_generator.state,g.learning=own[1],True
    return np.concatenate([a,q.go(W.AWAY,2000),q.go(W.HOME,500)]),q.exam(W.HOME)
for s in (1901,1902,1903):
    x,y=live(s,"exam"),live(s,"blind"); print(s,"exam = one blind step that sees nothing, all 5,000 steps:",np.array_equal(x[0],y[0]),"| last exam the same:",x[1]==y[1])
