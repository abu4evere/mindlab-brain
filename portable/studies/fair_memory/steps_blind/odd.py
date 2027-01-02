import json
from collections import defaultdict
ROOT='D:/mindlab/portable/output/steps_between'
L=['none','quarter','half','three','all']; A=['today','wide','bank','told']
E=defaultdict(set); few=[]; gaps=[]; st600=0; mx=0
for l in L:
  for a in A:
    for b in range(71000216,71000240):
      d=json.load(open(f'{ROOT}/{l}/{a}/{b}.json')); E[b].add(tuple(d['ends']))
      n=[sum(x[1]==p for x in d['bites']) for p in range(6)]
      for p in range(6):
        if n[p]<40: few.append((l,a,b,p,n[p]))
      t=[0]+[x[0] for x in d['bites']]+[d['ends'][-1]]
      g=max((y-x,x) for x,y in zip(t,t[1:])); gaps.append((g[0],g[1],l,a,b))
      for x in d['deaths']:
        mx=max(mx,x[2])
        if x[3] and x[2]>=600: st600+=1
print('distinct ends per bob',set(len(v) for v in E.values()), 'distinct over bobs',len({tuple(v) for v in E.values()}))
print('parts with <40 bites',few); print('longest gaps',sorted(gaps)[::-1][:12]); print('starved at >=600',st600,'max life',mx)
d=json.load(open(f'{ROOT}/three/bank/71000225.json'))
print(d['ends'],d['brains'],[sum(x[1]==p for x in d['bites']) for p in range(6)]); print([x for x in d['bites'] if x[1]==2]); print([x for x in d['deaths'] if x[1]in(1,2,3)])
