# In which lands does it pay to know the season? Best of four habits by hunger felt and by starving; m is set so that about 0.5 of `always` starve a year at most.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from one_body_heavy import *
HAB=("always","never","autumn","spring")
def habits(law,burn,w,m,cold,meal=.7,waste=0,years=9,reps=700):
    d=np.random.default_rng(3); h=np.full((4,reps),.3); F=np.zeros((4,reps)); a=np.zeros((4,2)); A=np.array([[1,1],[0,0],[1,0],[0,1]],bool)
    for t in range(800*years):
        p=(t/800)%1; e=d.random(reps)<(cold+(1-cold)*(1+np.cos(2*np.pi*p))/2)/m
        E=e[None]&(A[:,int(p>=.5)][:,None]|(h>=.1))
        h,F=step(h,F,E,law,burn,w,meal,waste); s=h>=1
        if t>=800: a+=np.c_[(np.minimum(1,h)**2).mean(1),s.mean(1)]
        h=np.where(s,.3,h); F=np.where(s,0,F)
    a/=800*(years-1); return 1000*a[:,0],800*a[:,1]
part=int(sys.argv[1]); rows=[]
grid=[(l,b,w,c,m) for l,b in (("always",400),("always",200),("hungry",400),("hungry",200),("hungry",100),("starving",1)) for w in (.25,.5,1,2) for c in (.25,0) for m in (30,50)]
for g in grid[part::3]:
    l,b,w,c,m=g; f,s=habits(l,b,w,m,c)
    print(f"{l:8s} fat {b:3d} weight {w:4.2f} winter {c:4.2f} every {m} | felt "+" ".join(f"{x:4.0f}" for x in f)+" | starved a year "+" ".join(f"{x:.2f}" for x in s)+" | "+("felt: AUTUMN BEST by %.0f " % (min(f[0],f[1],f[3])-f[2]) if f[2]<min(f[0],f[1],f[3]) else "felt: "+HAB[int(np.argmin(f))])+(" | starving: AUTUMN BEST" if s[2]<min(s[0],s[1],s[3]) else " | starving: "+HAB[int(np.argmin(s))]),flush=True)
