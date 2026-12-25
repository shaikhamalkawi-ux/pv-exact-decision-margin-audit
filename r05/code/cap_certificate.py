"""Exact capped-record threshold and attaining private weights from local resolution input."""
from fractions import Fraction as F
from pathlib import Path
import csv,json
import numpy as np
R=Path(__file__).resolve().parents[1]/'results'
data={str(y):[] for y in (2021,2022,2023)}
for z in csv.DictReader((R/'r05_local_resolution_import.csv').open()):
 if z['level']=='record':data[z['year']].append((z['label'],F(z['contrast'])))
res={};out=[]
for y,e in data.items():
 n=len(e);ordered=sorted(e,key=lambda x:x[1]);score=sum(z[1] for z in ordered);g=[ordered[-i-1][1]-ordered[i][1] for i in range(n//2)];total=sum(g)
 if total<score:res[y]={'first_loss':None,'lower_at_1':float((score-total)/n)};continue
 k=0;remain=score
 while g[k]<remain:remain-=g[k];k+=1
 step=remain/g[k];r=F(k,n)+step/n
 def witness(rem):
  z={}
  for i in range(int(rem)):
   z[ordered[i][0]]=F(2,n);z[ordered[-i-1][0]]=F(0)
  frac=rem-int(rem);i=int(rem)
  if frac:
   z[ordered[i][0]]=(1+frac)/n;z[ordered[-i-1][0]]=(1-frac)/n
  return z
 q=witness(r*n);rr=min(F(len(g),n),r+F(1,100));qr=witness(rr*n)
 d=dict(e);nom=F(1,n);assert sum(v-nom for v in q.values())==0 and sum(abs(v-nom) for v in q.values())/2==r
 assert all(0<=x<=2*nom for x in q.values());assert score/n+sum((v-nom)*d[k] for k,v in q.items())==0
 margin=score/n+sum((v-nom)*d[k] for k,v in qr.items())
 res[y]={'first_loss':float(r),'first_loss_exact':str(r),'lower_at_1':float((score-total)/n),'reversal_r':float(rr),'reversal_margin':float(margin),'max_weight':float(2*nom)}
 for label in sorted(set(q)|set(qr)):out.append([y,label,str(nom),str(q.get(label,nom)),str(qr.get(label,nom))])
with (R/'r05_cap2_witness.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['year','label','p','q_tie','q_reverse']);w.writerows(out)
(R/'r05_cap2_summary.json').write_text(json.dumps(res,indent=2));print(res)
