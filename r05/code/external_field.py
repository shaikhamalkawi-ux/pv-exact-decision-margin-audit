"""R05 independent-source audits. Raw data not distributed; acquisition manifest verifies bytes.
Mendeley V1 Jakarta workbook and PKINN Cocoa files; use normalized DC power separately."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import pandas as pd,numpy as np,zipfile,hashlib,json
from scipy.optimize import linprog
from tv_certificate import first_loss,tv_lower
from joint_tv import joint_lead,strict_example
ROOT=Path(__file__).resolve().parents[1]; S=ROOT/'private_sources';O=ROOT/'results'
def digest(b):return hashlib.sha256(b).hexdigest()
def ingest():
 import io
 j=zipfile.ZipFile(S/'sk24tnxkr8.zip'); names=[x for x in j.namelist() if x.endswith('.xlsx')];assert len(names)==1
 b=j.read(names[0]);assert digest(b)=='f126d7a50f0de50d3d9a2e67b9808724bafd60982ca5a27333d7c33ab90a9820'
 a=pd.read_excel(io.BytesIO(b),sheet_name='Raw_Data');cols=['Mono','Bifacial','Poly'];t=pd.to_datetime(a.Date.astype(str)+' '+a.Time.astype(str),errors='coerce')
 assert t.notna().all() and not t.duplicated().any()
 x=pd.DataFrame({'time':t,'ghi':a['Solar Irradiance (W/m²)'],'temp':a['Ambient Temp (°C)']})
 mismatch={}
 for c in cols:
  x[c]=a[f'Power {c} (W)']/100
  mismatch[c]={'max_abs_w':float((a[f'Power {c} (W)']-a[f'Voltage {c} (V)']*a[f'Current {c} (A)']).abs().max())}
 jmeta={'source_rows':len(x),'unique_days':t.dt.date.nunique(),'time_start':str(t.min()),'time_end':str(t.max()),'expected_30_day_10min_rows':4320,'source_sha256':digest(b),'power_vi_check':mismatch,'nominal_w':[100]*3,'source':'Mendeley V1 Jakarta; one actual day only'}
 print('Jakarta metadata',jmeta,flush=True)
 z=zipfile.ZipFile(S/'ckbnb4vmv9.zip');inner=z.read(next(k for k in z.namelist() if k.endswith('.zip')));assert digest(inner)=='7a77a7bfc62c6282343b2380764a7e1e46d917dd939d7adac0998409076e2967'
 f=zipfile.ZipFile(io.BytesIO(inner)); names=['xSi12922','mSi0166','Cocoa_HIT05667']; normalized=[];meta={}
 w=pd.ExcelFile(S/'nrel_original.xlsx');norm={}
 for n in names:
  id=n.replace('Cocoa_','');a=pd.read_excel(w,sheet_name=id,header=None);head=a[0].astype(str).str.contains('CFV Solar Test Laboratory Measurements',regex=False);ix=head.idxmax()
  g=a.iloc[ix+2:,[2,3,8]].apply(pd.to_numeric,errors='coerce').dropna();r=g[(g[2]==25)&(g[3]==1000)];assert len(r)==1 and float(r.iloc[0,2])>0
  norm[n]=float(r.iloc[0,2]); file=next(k for k in f.namelist() if k.endswith('/'+n+'.csv')); raw=f.read(file);p=pd.read_csv(io.BytesIO(raw));p['time']=pd.to_datetime(p.date,errors='coerce');assert p.time.notna().all() and not p.time.duplicated().any()
  # Preserve measurements rather than execute supplied third-party code. Check power vs Vmp*Imp.
  q=pd.DataFrame({'time':p.time,n:p['Pmp (W)']/norm[n],n+'_ghi':p['Global horizontal irradiance (W/m2)'],n+'_temp':p['Dry bulb temperature (degC)']})
  meta[n]={'rows':len(p),'sha256':digest(raw),'STC_corrected_W':norm[n],'deployment':str(a.iloc[3,0]),'VI_abs_error_p99_W':float((p['Pmp (W)']-p['Vmp (V)']*p['Imp (A)']).abs().quantile(.99))}
  normalized.append(q)
 cocoa=normalized[0].merge(normalized[1],on='time',validate='one_to_one').merge(normalized[2],on='time',validate='one_to_one')
 g=cocoa[[n+'_ghi' for n in names]];t=cocoa[[n+'_temp' for n in names]];weather=(g.max(axis=1)-g.min(axis=1)<=5)&(t.max(axis=1)-t.min(axis=1)<=.5)&g.notna().all(axis=1)&t.notna().all(axis=1)
 cmeta={'files':meta,'matched_three':len(cocoa),'unmatched_each':{n:meta[n]['rows']-len(cocoa) for n in names},'weather_disagreement':int((~weather).sum()),'source_sha256':digest(inner),'normalization':'2014 corrected CFV STC powers, not nameplate nor concurrent baseline; processed field Pmp in W equivalent DC maximum-power measurements'}
 cocoa=cocoa[weather].copy();cocoa['ghi']=g[weather].median(axis=1);cocoa['temp']=t[weather].median(axis=1)
 print('Cocoa metadata',cmeta,flush=True)
 return [('Jakarta',x,cols,jmeta),('Cocoa',cocoa,names,cmeta)]
def audit(site,x,names,meta):
 n0=len(x);num=['ghi','temp']+names;valid=np.isfinite(x[num]).all(axis=1);x=x[valid].copy();env=x.ghi.between(200,1300,inclusive='left')&x.temp.between(-10,60,inclusive='left');power=(x[names]>=-.02).all(axis=1)&(x[names]<=1.5).all(axis=1);x=x[env&power].copy();meta.update({'before_gate':n0,'invalid':int(n0-valid.sum()),'outside_env':int((~env).sum()),'outside_power_after_env':int((env&~power).sum()),'admitted':len(x),'admitted_days':int(x.time.dt.date.nunique())})
 if not len(x):return meta,[]
 x['coarse']=np.searchsorted([500,800],x.ghi,side='right')*3+np.searchsorted([20,30],x.temp,side='right')
 x['fine']=(np.searchsorted([200,350,500,650,800,1000,1300],x.ghi,side='right')-1)*6+np.searchsorted([-10,10,20,25,30,40,60],x.temp,side='right')-1
 x['day']=x.time.dt.date
 wits=[];res={}
 for level in ['record','coarse','fine','day']:
  if level=='record':lab=x.time.astype(str).tolist();X=x[names].to_numpy();p=np.ones(len(x))/len(x)
  else:
   g=x.groupby(level);lab=list(map(str,g.size().index));X=g[names].mean().to_numpy();p=g.size().to_numpy()/len(x)
  nominal=p@X;winner=int(np.argmax(nominal));entry={'cells':len(p),'nominal':dict(zip(names,map(float,nominal))),'winner':names[winner],'candidates':{}}
  for c,name in enumerate(names):
   pair={};difs=[]
   for j,n in enumerate(names):
    if j==c:continue
    # Opponent minus candidate. Rational quantization of contrasts at 1e-9; independent LP uses same representation.
    d=np.round((X[:,j]-X[:,c])*1e9).astype(np.int64);counts=Counter(d);v=[F(int(k),10**9) for k in d]
    pp=[F(1,len(x))]*len(x) if level=='record' else [F(int(z),len(x)) for z in x.groupby(level).size().values]
    fl=first_loss(v,pp);pair[n]=None if fl is None else float(fl)
    if fl is not None and fl>0:
     z,qq=tv_lower(v,pp,fl);assert z==0
     for l,p0,q0 in zip(lab,pp,qq):
      if q0!=p0:wits.append({'site':site,'level':level,'candidate':name,'comparison':n,'label':l,'p':str(p0),'q':str(q0)})
   # Full joint donor-receiver LP on all support resolutions; nominal winner and impossible pair are analytically certified.
   if c==winner:r=0.;q=p
   elif any(v is None for v in pair.values()):r=None;q=None
   else:r,q=joint_lead(X,p,c)
   if isinstance(r,(float,int)):
    assert r+1e-7>=max(pair.values())
    if q is not None and r>1e-10:
     for l,p0,q0 in zip(lab,p,q):
      if abs(q0-p0)>1e-12:wits.append({'site':site,'level':level,'candidate':name,'comparison':'JOINT','label':l,'p':repr(float(p0)),'q':repr(float(q0))})
   entry['candidates'][name]={'pair':pair,'joint':r}
  res[level]=entry
 # independent bootstrap full observed days of nominal differences, only >1 day.
 if x.day.nunique()>1:
  rng=np.random.default_rng(20261225);gs=x.groupby('day')[names].agg(['sum','count']); sums=np.array([gs[(n,'sum')] for n in names]).T;cnt=gs[(names[0],'count')].to_numpy();m=len(cnt)
  vals=[]
  for i in range(500):
   idx=rng.integers(m,size=m);vals.append(sums[idx].sum(axis=0)/cnt[idx].sum())
  a=np.asarray(vals);meta['day_bootstrap_nominal_contrast']={f'{names[i]}-{names[j]}':np.quantile(a[:,i]-a[:,j],[.025,.975]).tolist() for i in range(len(names)) for j in range(i+1,len(names))}
 meta['levels']=res
 return meta,wits
if __name__=='__main__':
 result={};wits=[]
 for site,x,names,m in ingest():
  result[site],w=audit(site,x,names,m);wits+=w;print(site,json.dumps(result[site],indent=2),flush=True)
 result['synthetic_counterexample']=strict_example()
 (O/'r05_external_summary.json').write_text(json.dumps(result,indent=2));pd.DataFrame(wits).to_csv(O/'r05_external_witnesses.csv',index=False)
