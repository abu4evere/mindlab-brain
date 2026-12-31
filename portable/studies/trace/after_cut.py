"""Counted AFTERWARDS (cut_copy_v1.md, "told only"): what the lines of the plan do not ask. The same moments with the other lesson, good, bad or neither, the land, how Snake is spread."""
import json,numpy as np,pathlib
out=pathlib.Path(__file__).resolve().parents[2] / 'output'
def sc(e): return 100/12*np.mean([g-b for g,b in e])
def rd(d): return {int(p.stem):json.loads(p.read_text()) for p in d.glob('*.json')}
def s(v):
    v=np.asarray(v,float); h=2.03*v.std(ddof=1)/len(v)**.5; return f"{v.mean():+.0f} [{v.mean()-h:+.0f},{v.mean()+h:+.0f}]"
for name,base in (('late (24)',out/'late'),('cut_all (48)',out/'cut_all'/'late')):
    for a in ('0','4','8','dice'):
        for w in ('copy','reach9','cut9'):
            d=base/w/f'own_{a}'
            if not d.exists(): continue
            R=rd(d); ids=sorted(R)
            E=[[e for e in R[i]['exams'] if e[0]>=6000] for i in ids]
            line=f"{name} {a:4s} {w:6s} own {s([np.mean([sc(e[1]) for e in x]) for x in E])}"
            if len(E[0][0])>2: line+=" | other lesson, same moments "+s([np.mean([sc(e[2]) for e in x]) for x in E])+", minus own "+s([np.mean([sc(e[2])-sc(e[1]) for e in x]) for x in E])
            g=100/36*np.mean([np.sum(np.array(e[1]),0) for x in E for e in x],0)
            L=np.mean([[t[1:] for t in R[i]['life'][6:]] for i in ids],(0,1))
            print(line,f"| good first {g[0]:.0f}, bad first {g[1]:.0f}, neither {100-g.sum():.0f} | last 2,000: good {L[0]:.0f}, bad {L[1]:.0f}, hunger {100*L[2]:.0f}; bodies {np.mean([R[i]['bodies'] for i in ids]):.0f}")
for w in ('copy','cut9'):
    R=rd(out/'cut_all'/'land'/w); v=[[x for x in r['lives'] if x['asked']] for r in R.values()]
    b=np.sum([x['by_hunger'] for q in v for x in q],0); print(w,'land: full',round(100*b[0]/b[:3].sum()),'good bites per 100 steps full, little, hungry',np.round(100*b[3:6]/b[:3],2),'alive',np.mean([r['alive'] for r in R.values()]), 'children by land',[round(100*np.mean([x['children'] for x in q])) for q in v])
for w in ('copy','cut9'):
    R=rd(out/'cut_all'/w/'worlds'); v=np.array([np.mean([l[1] for l in r['exam']]) for r in R.values()]); print(w,'Snake',round(v.mean(),1),'under 4:',(v<4).sum(),'over 20:',(v>20).sum())
