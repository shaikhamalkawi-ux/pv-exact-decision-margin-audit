"""Run source-conditioned Madinah analyses and exact corner verification."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,json,random
from madinah import *
from structured import *
OUT=Path(__file__).resolve().parent.parent/"results";OUT.mkdir(exist_ok=True)
def write(name,header,rows):
    with (OUT/name).open("w",newline="") as f:
        cw=csv.writer(f);cw.writerow(header);cw.writerows(rows)
def fmt(q):return ";".join(map(str,q))
def intervalstr(x):
    if x is None:return "EMPTY"
    a,b,c,d=x;return ("[" if c else "(")+str(a)+","+str(b)+("]" if d else ")")
def decision(lo,hi):return "MONO" if lo>0 else "POLY" if hi<0 else "ABSTAIN"
def brute_struct(X,w,rho,e,p,al,ah):
    lo,hi=differences(X,e,p);l,u=weights(w,rho)
    vals=[]
    for a in {al,ah}:
        for q in product(*zip(l,u)):
            den=sum(q);vals.append((dot(combined(lo,a),q)/den,dot(combined(hi,a),q)/den))
    return min(a for a,b in vals),max(b for a,b in vals)
def verify_interval(d,w,rho,iv):
    """Independent exact predicate at endpoints and between every possible root."""
    l,u=weights(w,rho)
    corners=list(product(*zip(l,u)))
    ds=[(dot(d[0],q),dot(d[1],q)) for q in corners]
    roots={F(0),F(1)}
    for a,b in ds:
        if a!=b:
            root=-b/(a-b)
            if 0<=root<=1:roots.add(root)
    xs=sorted(roots);xs+= [(a+b)/2 for a,b in zip(xs,xs[1:])]
    for alpha in xs:
        truth=all(alpha*a+(1-alpha)*b>0 for a,b in ds)
        deduced=False if iv is None else (alpha>iv[0] or alpha==iv[0] and iv[2]) and (alpha<iv[1] or alpha==iv[1] and iv[3])
        assert truth==deduced
    return len(xs)
def main():
    grid=[];ivrows=[];gap=[];rng=random.Random(13103);oracle_n=0;interval_n=0
    for p,rho,e in product((1,2,3),map(F,("0",".1",".2",".3",".4",".5")),map(F,("0",".001",".005",".01",".02"))):
        ilo,ihi=intervals(X,W,rho,e,p);dlo,dhi=differences(X,e,p)
        interval_n+=verify_interval(dlo,W,rho,ilo)
        interval_n+=verify_interval(tuple(tuple(-x for x in row) for row in dhi),W,rho,ihi)
        ivrows.append([p,str(rho),str(e),intervalstr(ilo),intervalstr(ihi)])
        for alpha in [F(j,20) for j in range(21)]:
          for delta in (F(0),F(1,10)):
            al=max(F(0),alpha-delta);ah=min(F(1),alpha+delta)
            (lo,la,lq),(hi,ha,hq)=bounds(X,W,rho,e,p,al,ah)
            assert (lo,hi)==brute_struct(X,W,rho,e,p,al,ah);oracle_n+=2
            assert dot(combined(dlo,la),lq)/sum(lq)==lo
            assert dot(combined(dhi,ha),hq)/sum(hq)==hi
            grid.append([p,str(rho),str(e),str(alpha),str(delta),str(al),str(ah),str(lo),str(hi),float(lo),float(hi),str(la),fmt(lq),str(ha),fmt(hq),decision(lo,hi)])
            if delta==0:
                rl,rh=box_relaxation(X,W,rho,e,p,alpha)
                assert rl<=lo<=hi<=rh
                gap.append([p,str(rho),str(e),str(alpha),str(lo),str(hi),str(rl),str(rh),decision(lo,hi),decision(rl,rh)])
    random_n=0
    for j in range(300):
      nx=rng.randrange(2,8)
      xx=tuple(tuple(tuple(F(rng.randrange(101),100) for _ in range(nx)) for _ in range(2)) for _ in range(2))
      ww=tuple(F(rng.randrange(1,11),10) for _ in range(nx))
      rho=F(rng.randrange(0,10),10);e=F(rng.randrange(0,21),100);p=rng.randrange(1,4)
      al,ah=sorted((F(rng.randrange(101),100),F(rng.randrange(101),100)))
      a,b=bounds(xx,ww,rho,e,p,al,ah);assert (a[0],b[0])==brute_struct(xx,ww,rho,e,p,al,ah)
      random_n+=2
    write("madinah_raw.csv",["band","dust_irradiance_W_m2","thermal_irradiance_W_m2","mono_dust_loss_pct","poly_dust_loss_pct","mono_thermal_loss_pct","poly_thermal_loss_pct"],[[BANDS[j],DUST_G[j],THERMAL_G[j],float(LOSS_DUST[0][j]),float(LOSS_DUST[1][j]),float(LOSS_THERMAL[0][j]),float(LOSS_THERMAL[1][j])] for j in range(4)])
    write("structured_grid.csv",["p","rho","epsilon","alpha","delta","alpha_lower","alpha_upper","lower","upper","lower_float","upper_float","alpha_lower_witness","q_lower","alpha_upper_witness","q_upper","status"],grid)
    write("structured_intervals.csv",["p","rho","epsilon","mono_strict_alpha","poly_strict_alpha"],ivrows)
    write("relaxation.csv",["p","rho","epsilon","alpha","shared_lower","shared_upper","independent_lower","independent_upper","shared_status","independent_status"],gap)
    from collections import Counter
    stats=dict(settings=len(grid),point_alpha_cases=len(gap),exact_verified_endpoints=oracle_n,random_endpoints=random_n,interval_predicate_checks=interval_n,structured_status=dict(Counter(row[-1] for row in grid)),fixed_shared_status=dict(Counter(row[-2] for row in gap)),fixed_independent_status=dict(Counter(row[-1] for row in gap)),recovered=sum(row[-2]!="ABSTAIN" and row[-1]=="ABSTAIN" for row in gap))
    (OUT/"structured_summary.json").write_text(json.dumps(stats,indent=2)+"\n")
    print(json.dumps(stats,indent=2))
if __name__=="__main__":main()
