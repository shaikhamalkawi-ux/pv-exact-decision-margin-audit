from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import json,csv
from field_tv import parse,averaged,vals,SCALE
from tv_certificate import compressed,first_loss,tv_lower,tv_upper
from hierarchical import group_profiles,eval_profile,flatten,PairProfile,status,dot,tv
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'results';O.mkdir(exist_ok=True)
R=list(map(F,['0','.05','.1','.2','.3','.5','1']))
S=list(map(F,['0','.01','.05','.1','.2','.3','.5','1']))
E=list(map(F,['0','.01','.02','.05']))
def write(name,rows):
 with (O/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def pack(x):return None if x is None else str(x)
def main():
 rows,grid,thresholds,summaries,transport,groups_csv,loc=[],[],[],{},[],[],{}
 old=list(csv.DictReader((O/'field_tv_grid.csv').open()))
 for y in (2021,2022,2023):
  groups,months,pairs,st=parse(y);print(y,'admitted',st['admitted'],flush=True)
  d,p=averaged(groups);loc[y]=(d,p); g=[compressed(vals(groups[k]),SCALE) for k in sorted(groups)]
  profiles=group_profiles(g);flat=PairProfile(*compressed(vals(pairs),SCALE))
  assert flat.lo.mean==dot(d,p)
  # Complete prior R04 regression at original radii and errors
  reg=0
  for x in old:
   if int(x['year'])!=y:continue
   r,e=F(x['tv']),F(x['epsilon']);lo,hi=flat.bounds(r) if x['model']=='record' else (tv_lower(d,p,r)[0],tv_upper(d,p,r)[0])
   assert (lo-e,hi+e)==(F(x['lower_exact']),F(x['upper_exact']));reg+=2
  fl=first_loss(*compressed(vals(pairs),SCALE)); gf=first_loss(d,p)
  summaries[str(y)]={'counts':dict(st),'nominal':float(dot(d,p)),'nominal_exact':str(dot(d,p)),'group_min':float(min(d)),'record_min':float(flat.lo.low),'record_first_loss':pack(fl),'record_first_loss_float':None if fl is None else float(fl),'group_first_loss':pack(gf),'prior_endpoint_regression':reg}
  for k,(v,c) in enumerate(g):
   for z,w in zip(v,c):
    groups_csv.append(dict(year=y,group=k,contrast=str(z),conditional_mass=str(w),group_mass=str(p[k])))
  for s in S:
   lower=[f.bounds(s)[0] for f in profiles];upper=[f.bounds(s)[1] for f in profiles]
   for e in E:
    loss=first_loss(lower,p,e);thresholds.append(dict(year=y,s=str(s),epsilon=str(e),first_loss_r=pack(loss),first_loss_float=None if loss is None else float(loss)))
   for r in R:
    l0,h0=eval_profile(profiles,p,r,0)
    l,h=eval_profile(profiles,p,r,s)
    L,H=flat.bounds(r+(1-r)*s)
    assert L<=l<=l0<=h0<=h<=H
    if s==0:assert(l,h)==(l0,h0)
    if r==s==1:assert(l,h)==flat.bounds(1)
    if s>0:
     prev=S[S.index(s)-1];lp,hp=eval_profile(profiles,p,r,prev);assert l<=lp<=hp<=h
    if r>0:
     prev=R[R.index(r)-1];lp,hp=eval_profile(profiles,p,prev,s);assert l<=lp<=hp<=h
    for e in E:
     grid.append(dict(year=y,r=str(r),s=str(s),effective_r=str(r+(1-r)*s),epsilon=str(e),lower=str(l-e),upper=str(h+e),group_lower=str(l0-e),group_upper=str(h0+e),flat_lower=str(L-e),flat_upper=str(H+e),lower_float=float(l-e),upper_float=float(h+e),hier=status(l-e,h+e),grouped=status(l0-e,h0+e),flat=status(L-e,H+e)))
  print(y,'nominal',summaries[str(y)]['nominal'],'first_loss',summaries[str(y)]['record_first_loss_float'],'regression endpoints',reg,flush=True)
 for y,z in ((2021,2022),(2021,2023),(2022,2023)):
  a,p=loc[y];b,q=loc[z];rho=tv(p,q);l,h=tv_lower(a,p,rho)[0],tv_upper(a,p,rho)[0];target=dot(b,q);nom=dot(a,p);mix=dot(a,[j-i for i,j in zip(p,q)]);within=dot([j-i for i,j in zip(a,b)],q);assert target-nom==mix+within
  transport.append(dict(reference=y,target=z,TV=float(rho),nominal_reference=float(nom),nominal_target=float(target),mix=float(mix),within=float(within),transported_lower=float(l),transported_upper=float(h),outside=not(l<=target<=h)))
 write('r05_field_hierarchical.csv',grid);write('r05_field_thresholds.csv',thresholds);write('r05_field_transport.csv',transport);write('r05_field_local_import.csv',groups_csv)
 for y in (2021,2022,2023):
  g=[x for x in grid if x['year']==y]
  summaries[str(y)]['grid_status']={k:dict(Counter(x[k] for x in g)) for k in ('grouped','hier','flat')}
  summaries[str(y)]['grouped_only_vs_hier']=sum(x['grouped']!='ABSTAIN' and x['hier']=='ABSTAIN' for x in g)
  summaries[str(y)]['hier_only_vs_flat']=sum(x['hier']!='ABSTAIN' and x['flat']=='ABSTAIN' for x in g)
 summaries['transport']=transport; (O/'r05_field_summary.json').write_text(json.dumps(summaries,indent=2));print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
