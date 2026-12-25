"""DKASC independent observation audit. Requires source CSVs acquired from operator.
Does not redistribute any original record; private derived outputs only.
Source: Desert Knowledge Australia Centre, Download Data: arrays 19/20 Sungrid (2010), Alice Springs.
Original downloaded 10/12/2026 by the user's 32c project; verified 25/12/2026.
"""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_EVEN
from fractions import Fraction as F
from collections import Counter,defaultdict
from datetime import datetime
import csv,hashlib,json,sys
from tv_certificate import tv_lower,tv_upper,first_loss,compressed
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'private_sources'; OUT=ROOT/'results'
HASH={2021:"a870b6f0429ed4f43115f545cef9b54060ba8612dd2c9d294ed833b78f574fd1",2022:'3baa3a97a41393d966796718b2a50e603d53fe523e04592e193e2540444b2360',2023:'de18a4d158c49879ca43176d0b20b361733018fbc5fb468adf046c8f32dcfa05'}
COLS=['timestamp','98_DKA_M8_B_Phase_Active_Power','68_DKA_M8_C_Phase_Active_Power','101_DKA_WeatherStation_Weather_Temperature_Celsius','101_DKA_WeatherStation_Global_Horizontal_Radiation']
SCALE=5_000_000
RADII=[F(0),F(1,100),F(2,100),F(5,100),F(1,10),F(2,10),F(3,10),F(1,2),F(1)]
ERRORS=[F(0),F(1,100),F(2,100),F(5,100)]
def vals(rows):
    return [a-b for a,b in rows]
def qkw(raw):
    return int((Decimal(raw)*1_000_000).quantize(Decimal(1),rounding=ROUND_HALF_EVEN))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def parse(y):
    p=SRC/f'asp{y}.csv'
    assert sha(p)==HASH[y],f'wrong source bytes: {p}'
    groups=defaultdict(list); months=defaultdict(list); allrows=[]; times=set(); stats=Counter()
    with p.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f); h=next(reader); ix=[h.index(k) for k in COLS]
        for row in reader:
            stats['source_rows']+=1
            try:t=datetime.fromisoformat(row[ix[0]])
            except ValueError:stats['bad_time']+=1;continue
            if t.year!=y:stats['outside_calendar_year']+=1;continue
            if t.second!=0 or t.minute%5!=0:stats['off_clock']+=1;continue
            assert t not in times,'duplicate timestamp'
            times.add(t)
            try:
                a,b=qkw(row[ix[1]]),qkw(row[ix[2]])
                temp=Decimal(row[ix[3]]);g=Decimal(row[ix[4]])
                if not temp.is_finite() or not g.is_finite():raise ValueError
            except Exception:stats['missing_or_invalid']+=1;continue
            if not (200<=g<1300 and -10<=temp<60):stats['outside_environment_gate']+=1;continue
            if not (-100000<=a<=7_500_000 and -100000<=b<=7_500_000):stats['outside_power_gate']+=1;continue
            gb=0 if g<500 else 1 if g<800 else 2
            tb=0 if temp<20 else 1 if temp<30 else 2
            v=(a,b);groups[gb*3+tb].append(v);months[t.month].append(v);allrows.append(v)
    stats.update({'admitted':len(allrows),'expected_clock_rows':105120,'missing_clock_rows':105120-len(times),'negative_margin_rows':sum(a<b for a,b in allrows),'tie_rows':sum(a==b for a,b in allrows),'zero_a':sum(a==0 for a,b in allrows),'zero_b':sum(b==0 for a,b in allrows)})
    assert len(groups)==9 and min(map(len,groups.values()))>=30
    return groups,months,allrows,stats

def averaged(groups):
    n=sum(map(len,groups.values())); v=[];p=[]
    for k in sorted(groups):
        rows=groups[k];v.append(F(sum(vals(rows)),len(rows)*SCALE));p.append(F(len(rows),n))
    return v,p

def s(x):return None if x is None else str(x)
def outrow(bounds,e):
    lo,hi=bounds
    return [str(lo-e),str(hi+e),float(lo-e),float(hi+e),'MONO' if lo>e else 'POLY' if hi<-e else 'ABSTAIN']

def main():
    OUT.mkdir(exist_ok=True)
    summaries={};all_data={};field=[];bins=[];monthly=[];thresholds=[]
    for y in [2022,2023]:
        groups,months,rows,stats=parse(y);all_data[y]=(groups,months,rows)
        gv,gp=averaged(groups);sv,sp=compressed(vals(rows),SCALE)
        nominal=sum(a*b for a,b in zip(gv,gp))
        assert nominal==sum(a*b for a,b in zip(sv,sp))
        for k in range(9):
            rr=groups[k];n=len(rr)
            bins.append([y,k,k//3,k%3,n,str(gp[k]),str(F(sum(a for a,b in rr),n*SCALE)),str(F(sum(b for a,b in rr),n*SCALE)),str(gv[k]),float(gv[k])])
        for month,rr in sorted(months.items()):
            v,p=compressed(vals(rr),SCALE)
            monthly.append([y,month,len(rr),float(F(sum(vals(rr)),len(rr)*SCALE)),s(first_loss(v,p)),float(first_loss(v,p)) if first_loss(v,p) is not None else 'NO_LOSS'])
        cached={k:{r:(tv_lower(v,p,r)[0],tv_upper(v,p,r)[0]) for r in RADII} for k,v,p in [('regime',gv,gp),('record',sv,sp)]}
        for e in ERRORS:
            for name,v,p in [('regime',gv,gp),('record',sv,sp)]:
                fl=first_loss(v,p,e);thresholds.append([y,name,str(e),s(fl),float(fl) if fl is not None else 'NO_LOSS'])
            for radius in RADII:
                g=outrow(cached['regime'][radius],e);raw=outrow(cached['record'][radius],e)
                assert F(raw[0])<=F(g[0]) and F(raw[1])>=F(g[1]),(y,e,radius)
                for name,z in [('regime',g),('record',raw)]:field.append([y,name,str(radius),str(e),*z])
        # Rating perturbation is denominator scenario, not verified rating metrology.
        # Worst mono-poly under independent relative capacity errors ±1%: a/1.01 - b/.99.
        n=len(rows);rating_lo=F(sum(a for a,b in rows),n*SCALE)*F(100,101)-F(sum(b for a,b in rows),n*SCALE)*F(100,99)
        rating_hi=F(sum(a for a,b in rows),n*SCALE)*F(100,99)-F(sum(b for a,b in rows),n*SCALE)*F(100,101)
        summaries[str(y)]={'counts':dict(stats),'nominal':float(nominal),'nominal_exact':str(nominal),'regime_min':float(min(gv)),'regime_max':float(max(gv)),'record_min':float(min(sv)),'record_max':float(max(sv)),'record_first_loss_exact':s(first_loss(sv,sp)),'record_first_loss':float(first_loss(sv,sp)) if first_loss(sv,sp) is not None else None,'regime_first_loss':s(first_loss(gv,gp)),'rating_1pct_nominal_low':float(rating_lo),'rating_1pct_nominal_high':float(rating_hi),'distinct_record_contrasts':len(sv)}
    v0,p0=averaged(all_data[2022][0]);v1,p1=averaged(all_data[2023][0])
    mix=sum((b-a)*d for a,b,d in zip(p0,p1,v0));within=sum(b*(d1-d0) for b,d0,d1 in zip(p1,v0,v1))
    tv=sum(abs(a-b) for a,b in zip(p0,p1))/2
    lo,_=tv_lower(v0,p0,tv);hi,_=tv_upper(v0,p0,tv);shift=sum(b*d for b,d in zip(p1,v0))
    assert lo<=shift<=hi and sum(x*y for x,y in zip(p1,v1))-sum(x*y for x,y in zip(p0,v0))==mix+within
    summaries['cross_year']={'tv':float(tv),'tv_exact':str(tv),'mix_effect':float(mix),'within_effect':float(within),'transport_2022_contrast_at_2023_mixture':float(shift),'2022_tv_lower':float(lo),'2022_tv_upper':float(hi)}
    for name,header,rr in [('field_tv_grid.csv',['year','model','tv','epsilon','lower_exact','upper_exact','lower','upper','status'],field),('field_regimes.csv',['year','regime','g_bin','t_bin','n','p','mono_mean','poly_mean','contrast_exact','contrast'],bins),('field_monthly.csv',['year','month','n','nominal','first_loss_exact','first_loss'],monthly),('field_thresholds.csv',['year','model','epsilon','first_loss_exact','first_loss'],thresholds)]:
        with (OUT/name).open('w',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(rr)
    (OUT/'field_summary.json').write_text(json.dumps(summaries,indent=2))
    print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
