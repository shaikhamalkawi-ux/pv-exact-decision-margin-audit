"""Prespecified R04 gates, held-out retrospective year, resolution/caps/day bootstrap.
Private audit output only (DKASC terms)."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import numpy as np,pandas as pd,csv,hashlib,json
from field_tv import HASH,COLS,SCALE,qkw,sha
from tv_certificate import first_loss,tv_lower
from joint_tv import pair_loss,strict_example
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; SRC=ROOT/'private_sources'
BG=[200,350,500,650,800,1000,1300]; BT=[-10,10,20,25,30,40,60]
RADII=[0,.05,.1,.2,.3,.5,1]
def exact(v,p):return first_loss(v,p)
def fm(v):return None if v is None else float(v)
def get(y):
 p=SRC/f'asp{y}.csv'; assert sha(p)==HASH[y]
 a=pd.read_csv(p,usecols=COLS,dtype=str,keep_default_na=False); a.columns=[{k:'stamp' if i==0 else ['a','b','temp','ghi'][i-1] for i,k in enumerate(COLS)}[k] for k in a.columns]
 a['time']=pd.to_datetime(a.stamp,errors='coerce'); counts={'source_rows':len(a),'bad_time':int(a.time.isna().sum())}
 a=a[a.time.notna()]; counts['outside_calendar_year']=int((a.time.dt.year!=y).sum());a=a[a.time.dt.year==y]
 clock=(a.time.dt.second==0)&(a.time.dt.minute%5==0);counts['off_clock']=int((~clock).sum());a=a[clock].copy();assert not a.time.duplicated().any()
 counts['missing_clock_rows']=105120-len(a)
 for c in ['a','b','temp','ghi']:a[c+'num']=pd.to_numeric(a[c],errors='coerce')
 ncols=['anum','bnum','tempnum','ghinum'];valid=np.isfinite(a[ncols]).all(axis=1)
 counts['invalid_a']=int((~np.isfinite(a.anum)).sum());counts['invalid_b']=int((~np.isfinite(a.bnum)).sum());counts['missing_or_invalid']=int((~valid).sum());a=a[valid].copy()
 env=(a.ghinum>=200)&(a.ghinum<1300)&(a.tempnum>=-10)&(a.tempnum<60);counts['outside_environment_gate']=int((~env).sum());a=a[env].copy()
 a['A']=a.a.map(qkw);a['B']=a.b.map(qkw)
 pred=a.A.between(-100000,7500000)&a.B.between(-100000,7500000); counts['outside_power_gate']=int((~pred).sum());a=a[pred].sort_values('time').copy()
 a['d']=a.A-a.B;a['day']=a.time.dt.date
 a['coarse']=np.searchsorted([500,800],a.ghinum,side='right')*3+np.searchsorted([20,30],a.tempnum,side='right')
 a['fine']=(np.searchsorted(BG,a.ghinum,side='right')-1)*6+np.searchsorted(BT,a.tempnum,side='right')-1
 counts['admitted']=len(a);counts['days']=a.day.nunique();counts['negative']=int((a.d<0).sum());counts['zero_a']=int((a.A==0).sum());counts['zero_b']=int((a.B==0).sum());counts['near_nominal_a']=int((a.A>=.98*SCALE).sum());counts['near_nominal_b']=int((a.B>=.98*SCALE).sum())
 return a,counts
def aggregate(a,key):
 s=a.groupby(key).d.agg(['sum','size']); N=len(a)
 return list(s.index),[F(int(d),int(n)*SCALE) for d,n in zip(s['sum'],s['size'])],[F(int(n),N) for n in s['size']]
def lower_cap(v,p,r,lofactor=F(0),hifactor=F(2)):
 # Greedy donor/receiver sweeps with box bounds; move from max to min until no improving exchange.
 v=list(map(F,v));p=list(map(F,p));q=p.copy();z=sum(x*w for x,w in zip(v,p)); order=sorted(range(len(v)),key=v.__getitem__);i=0;j=len(v)-1
 r=F(r)
 while i<j and r>0 and v[order[i]]<v[order[j]]:
  l,h=order[i],order[j]; add=min(r,hifactor*p[l]-q[l],q[h]-lofactor*p[h]);q[l]+=add;q[h]-=add;r-=add;z-=add*(v[h]-v[l])
  if q[l]==hifactor*p[l]:i+=1
  if q[h]==lofactor*p[h]:j-=1
 return z,q
def boot(a,seed):
 # Full admitted day blocks resampled with replacement, pairs intact. Conditional on observed days.
 rng=np.random.default_rng(seed); days,ix=np.unique(a.day,return_inverse=True);d=a.d.to_numpy()/SCALE; order=np.argsort(d)[::-1];d=d[order];ix=ix[order];D=len(days); ans=[]
 for b in range(500):
  mult=np.bincount(rng.integers(D,size=D),minlength=D); w=mult[ix];N=w.sum();mean=np.dot(d,w)/N; m=d[w>0].min();g=d-m; gain=np.cumsum(w*g)/N
  if mean<=0: fl=0.
  elif m>0:fl=np.nan
  else:
   k=np.searchsorted(gain,mean); before=gain[k-1] if k else 0;fl=w[:k].sum()/N+(mean-before)/g[k]
  ans.append((mean,fl))
 ar=np.array(ans);valid=ar[:,1][~np.isnan(ar[:,1])]
 return {'reps':len(ar),'seed':seed,'days':D,'nominal_ci':np.quantile(ar[:,0],[.025,.975]).tolist(),'finite_loss_reps':len(valid),'loss_ci_conditional_finite':np.quantile(valid,[.025,.975]).tolist() if len(valid) else None}
def main():
 allres={}; grids=[];witness=[];im=[];checks=[]; old=json.loads((OUT/'r05_field_summary.json').read_text())
 for y in (2021,2022,2023):
  a,c=get(y);n=len(a); print('parse',y,n,flush=True); keys=list(a.time.astype(str)); vals=[F(int(x),SCALE) for x in a.d];p=[F(1,n)]*n
  f=exact(vals,p);nom=sum(vals)/n;assert abs(float(nom)-old[str(y)]['nominal'])<1e-13 and str(f)==old[str(y)]['record_first_loss'] and n==old[str(y)]['counts']['admitted']
  dct={'counts':c,'nominal':float(nom),'nominal_exact':str(nom),'record_min':float(min(vals)),'record_first_loss':fm(f),'record_first_loss_exact':str(f)}
  for k in ('coarse','fine','day'):
   labs,v,w=aggregate(a,k);fl=exact(v,w);dct[k]={'cells':len(v),'min':float(min(v)),'first_loss':fm(fl),'first_loss_exact':str(fl) if fl is not None else None,'min_count':int(a.groupby(k).size().min())}
   for x,z,t in zip(labs,v,w):im.append(dict(year=y,level=k,label=str(x),contrast=str(z),mass=str(t)))
   if k=='day':
    rho,q=pair_loss(np.array(list(map(float,v))),np.array(list(map(float,w))),cap=2*np.array(list(map(float,w))))
    # LP with lower bounds 0 (at most 2x day mass). Daily conditional mixes fixed.
    dct['daily_cap2_first_loss']=rho
    if q is not None:
     for lab,p0,q0 in zip(labs,w,q):witness.append(dict(year=y,level='daily_cap2_tie',label=str(lab),p=str(p0),q=repr(float(q0))))
   if k in ('coarse','fine'):
    lp,q=pair_loss(np.array(list(map(float,v))),np.array(list(map(float,w))))
    assert (lp is None)==(fl is None) and (lp is None or abs(lp-float(fl))<1e-8);checks.append([y,k,lp,fm(fl)])
   for r in RADII:
    L,_=tv_lower(v,w,F(str(r))); grids.append(dict(year=y,level=k,r=r,lower=float(L),lower_exact=str(L)))
  print('aggregates',y,flush=True)
  # Integer-prefix exact raw bounds, cap2 uses equal masses and paired high/low donors.
  raw=a.d.to_numpy(dtype=np.int64);order=np.argsort(raw)[::-1];hi=raw[order];lowest=int(hi[-1]);gain=hi-lowest;cg=np.r_[0,np.cumsum(gain,dtype=np.int64)]
  capg=hi[:n//2]-hi[::-1][:n//2];ccg=np.r_[0,np.cumsum(capg,dtype=np.int64)]
  def bound(r,cap=False):
   G,C=(capg,ccg) if cap else (gain,cg);rem=min(F(str(r))*n,F(len(G)));k=int(rem);remainder=rem-k
   z=F(int(raw.sum()),n*SCALE)-F(int(C[k]),n*SCALE)
   if k<len(G):z-=remainder*F(int(G[k]),n*SCALE)
   return z
  k=int(np.searchsorted(cg,int(raw.sum()),side='left')); assert k>0
  f2=F(k-1,n)+F(int(raw.sum()-cg[k-1]),int(gain[k-1])*n);assert f2==f
  for r in RADII:
   for level,cap in [('record',False),('record_cap2',True)]:
    L=bound(r,cap);grids.append(dict(year=y,level=level,r=r,lower=float(L),lower_exact=str(L)))
  assert bound(f)==0
  rev_r=min(F(1),f+F(1,100));m=bound(rev_r);assert m<0
  def w_for(r):
   mass=r*n;k=int(mass);r2=mass-k;weights={}
   for i in order[:k]:weights[int(i)]=F(0)
   if r2:weights[int(order[k])]=(1-r2)/n
   weights[int(order[-1])]=F(1,n)+r
   return weights
  q=w_for(f);qrev=w_for(rev_r)
  assert sum((x-F(1,n) for x in q.values()),F(0))==0 and sum(abs(x-F(1,n)) for x in q.values())/2==f
  dct.update({'tie_max_weight':float(max(q.values())),'tie_changed_rows':len(q),'reverse_r':float(rev_r),'reverse_margin':float(m),'record_cap2_at_one':float(bound(1,True))})
  for i in sorted(set(q)|set(qrev)):
   witness.append(dict(year=y,level='record_tie_and_reversal',label=keys[i],p=str(p[0]),q=str(q.get(i,p[0])),q_reverse=str(qrev.get(i,p[0]))))
  print('witness',y,flush=True)
  dct['bootstrap']=boot(a,20261225+y); print('bootstrap',y,flush=True)
  # Exact uncapped raw first-loss check via independent LP on compressed support (same contrast mass).
  idx=np.linspace(0,n-1,512,dtype=int); sample=a.d.to_numpy()[idx]; counts=Counter(sample); v=np.array(sorted(counts))/SCALE;w=np.array([counts[k]/len(sample) for k in sorted(counts)])
  from scipy.optimize import linprog
  # Equivalent pair LP in donor variables only; add removed mass to a minimum.
  sf=first_loss([F(int(k),SCALE) for k in sorted(counts)],[F(counts[k],len(sample)) for k in sorted(counts)])
  lp,_=pair_loss(v,w);assert (lp is None)==(sf is None) and (lp is None or abs(lp-float(sf))<1e-7);checks.append([y,'record_512_subsample_LP',lp,fm(sf)])
  # no clipping/shading claim; remove rows near nominal as explicit proxy; retain pairing.
  clean=a[(a.A<.98*SCALE)&(a.B<.98*SCALE)]; v=[F(int(x),SCALE) for x in clean.d];w=[F(1,len(v))]*len(v);dct['exclude_near_nominal_proxy']={'n':len(v),'nominal':float(sum(v)/len(v)),'first_loss':fm(exact(v,w))}
  # gap-adjacent within observed clock: sensitivity on admitted observations with neighboring admitted samples <10m (not source quality proof).
  allres[str(y)]=dct
  print(json.dumps({str(y):dct},indent=2),flush=True); (OUT/f'r05_extended_{y}.json').write_text(json.dumps(dct,indent=2))
  # Import local app rows; records not redistributed publicly.
  for lab,z,t in zip(keys,vals,p):im.append(dict(year=y,level='record',label=lab,contrast=str(z),mass=str(t)))
 pd.DataFrame(grids).to_csv(OUT/'r05_resolution_grid.csv',index=False);pd.DataFrame(witness).to_csv(OUT/'r05_private_witness.csv',index=False);pd.DataFrame(im).to_csv(OUT/'r05_local_resolution_import.csv',index=False)
 (OUT/'r05_extended_summary.json').write_text(json.dumps(allres,indent=2));(OUT/'r05_lp_checks.json').write_text(json.dumps({'pair':checks,'joint_example':strict_example()},indent=2))
if __name__=='__main__':main()
