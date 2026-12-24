"""Independent LP and coarsening checks for locally regenerated field outputs."""
import csv
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import numpy as np
from scipy.optimize import linprog
from field_tv import parse,averaged,SCALE
root=Path(__file__).resolve().parents[1]; P=root/'results'
R=list(csv.DictReader((P/'field_regimes.csv').open())); G=list(csv.DictReader((P/'field_tv_grid.csv').open()))
nchecks=0; gap_checks=0
for y in ['2022','2023']:
 rows=[x for x in R if x['year']==y]; d=np.array([float(F(x['contrast_exact'])) for x in rows]); p=np.array([float(F(x['p'])) for x in rows]); n=len(d)
 A=np.vstack([np.hstack([np.eye(n),-np.eye(n)]),np.hstack([-np.eye(n),-np.eye(n)]),np.r_[np.zeros(n),np.ones(n)]])
 groups,_,_,_=parse(int(y)); means,masses=averaged(groups); assert means==[F(x['contrast_exact']) for x in rows]
 e=[F(a-b,SCALE)-means[g] for g,rr in sorted(groups.items()) for a,b in rr]
 span=max(e)-min(e)
 print(f'{y}: exact within-cell residual span {span} ({float(span):.9f})')
 grouped={(x['tv'],x['epsilon']):x for x in G if x['year']==y and x['model']=='regime'}
 record={(x['tv'],x['epsilon']):x for x in G if x['year']==y and x['model']=='record'}
 for key,g in grouped.items():
  r=F(g['tv']); u=record[key]
  gl=F(g['lower_exact'])-F(u['lower_exact']); gh=F(u['upper_exact'])-F(g['upper_exact'])
  assert 0<=gl<=r*span and 0<=gh<=r*span
  gap_checks+=2
  if g['epsilon']!='0':continue
  b=np.r_[p,-p,2*float(r)]
  for sign,col in [(1,'lower'),(-1,'upper')]:
   z=linprog(np.r_[sign*d,np.zeros(n)],A_ub=A,b_ub=b,A_eq=[np.r_[np.ones(n),np.zeros(n)]],b_eq=[1],bounds=(0,None),method='highs')
   assert z.success and abs(sign*z.fun-float(g[col]))<1e-9
   nchecks+=1
assert nchecks==36 and gap_checks==144
print(f'{nchecks} field regime extrema matched independent SciPy/HiGHS LP; {gap_checks} exact coarsening and residual-gap inequalities passed.')
print(Counter((g['model'],g['status']) for g in G))
