"""Exact endpoint audit of a monotone transformed weighted score.
Input attribution: Malkawi et al., Energies 19(16), 3908 (2026), Tables 4–5.
The scoring family here is NEW and is not the parent's Einstein aggregation.
"""
from fractions import Fraction as F
from itertools import product
import csv
from pathlib import Path

NAMES=("PERC","TOPCon","HJT")
CRITERIA=("Efficiency","Thermal resistance","Dust tolerance","UV resistance","Cost effectiveness")
X=tuple(tuple(F(v) for v in row) for row in (
 ("0.78","0.65","0.60","0.978","0.80"),
 ("0.92","0.80","0.72","0.968","0.70"),
 ("0.88","0.88","0.85","0.989","0.65")))
W=tuple(map(F,("0.173","0.228","0.258","0.207","0.134")))

def bounds(i,k,rho,eps,p=1):
    rho,eps=F(rho),F(eps)
    if not (0<=rho<1 and 0<=eps<=1 and p in (1,2,3) and i!=k and i in range(3) and k in range(3)):
        raise ValueError("Invalid input")
    # Fixed nominal scores; separate score-entry intervals clipped to [0,1].
    lo=[max(F(0),a-eps)**p-min(F(1),b+eps)**p for a,b in zip(X[i],X[k])]
    hi=[min(F(1),a+eps)**p-max(F(0),b-eps)**p for a,b in zip(X[i],X[k])]
    # q_j = W_j(1 +/- rho), then normalize q. Linear-fractional extrema at vertices.
    vals=[]
    for s in product((-1,1),repeat=5):
        q=[w*(1+sgn*rho) for w,sgn in zip(W,s)]
        den=sum(q)
        vals.append((sum(a*d for a,d in zip(q,lo))/den,
                     sum(a*d for a,d in zip(q,hi))/den,s))
    low=min(vals,key=lambda v:v[0]); high=max(vals,key=lambda v:v[1])
    return low[0],high[1],low[2],high[2]

def audit(rho,eps,p):
    pair={(i,k):bounds(i,k,rho,eps,p) for i in range(3) for k in range(3) if i!=k}
    winners=[NAMES[i] for i in range(3) if all(pair[i,k][0]>0 for k in range(3) if i!=k)]
    # Not excluded != proven attainable best; avoid claiming exact possible-winner set.
    not_excluded=[NAMES[i] for i in range(3) if all(pair[i,k][1]>=0 for k in range(3) if i!=k)]
    return pair,winners,not_excluded

def run():
    out=Path(__file__).with_name("results.csv")
    with out.open("w",newline="") as f:
        wr=csv.writer(f);wr.writerow(["p","weight_rel_radius","entry_abs_radius","A","B","lower_exact","upper_exact","lower_decimal","upper_decimal","lower_weight_corner","upper_weight_corner","guaranteed_best","not_excluded"])
        for p,rho,eps in product((1,2,3),("0","0.10","0.20","0.30"),("0","0.005","0.01","0.02","0.03","0.05","0.10")):
            pair,winners,ne=audit(rho,eps,p)
            for (i,k),(lo,hi,ls,hs) in pair.items():
                wr.writerow([p,rho,eps,NAMES[i],NAMES[k],str(lo),str(hi),float(lo),float(hi),str(ls),str(hs),";".join(winners),";".join(ne)])
    for p in (1,2,3):
        for eps in ("0","0.01","0.02","0.05"):
            pair,winners,ne=audit("0.20",eps,p)
            print(p,eps,[(NAMES[k],round(float(pair[2,k][0]),6)) for k in (0,1)],winners or ["ABSTAIN"],ne)

if __name__=="__main__": run()
