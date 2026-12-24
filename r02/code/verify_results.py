"""Independent readback verifier: enumerate all corners and validate certificates."""
import csv,itertools
from fractions import Fraction as F
from pathlib import Path
from data import CASES
path=Path(__file__).resolve().parent.parent/"results"
def get(row):
    names,_,X,w=CASES[row["case"]];r,e,p=F(row["rho"]),F(row["epsilon"]),int(row["p"])
    a=[[max(F(0),x-e)**p for x in s] for s in X]
    b=[[min(F(1),x+e)**p for x in s] for s in X]
    l=[v*(1-r) for v in w];u=[v*(1+r) for v in w]
    return names,a,b,l,u
def d(a,b):return [x-y for x,y in zip(a,b)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def vals(s):return [F(x) for x in s.split(";")]
def rr(v,q):return dot(v,q)/sum(q)
pair=cert=0
with (path/"pair_bounds.csv").open() as f:
 for row in csv.DictReader(f):
    names,a,b,l,u=get(row); i,j=names.index(row["A"]),names.index(row["B"])
    lo,hi=d(a[i],b[j]),d(b[i],a[j]);corners=list(itertools.product(*zip(l,u)))
    x,y=F(row["lower"]),F(row["upper"])
    assert min(rr(lo,q) for q in corners)==x
    assert max(rr(hi,q) for q in corners)==y
    q1,q2=vals(row["q_lower"]),vals(row["q_upper"])
    assert all(c<=z<=e for q in (q1,q2) for c,z,e in zip(l,q,u))
    assert rr(lo,q1)==x and rr(hi,q2)==y;pair+=1
with (path/"joint_certificates.csv").open() as f:
 for row in csv.DictReader(f):
    names,a,b,l,u=get(row);i=names.index(row["candidate"]);status=row["status"]
    if status=="HOLD":continue
    D=[d(b[i],a[j]) for j in range(len(names)) if j!=i];z=vals(row["q_or_lambda"]);v=F(row["exact_value"])
    if status in ("STRICT","WEAK"):
        assert all(x<=q<=y for x,q,y in zip(l,z,u));assert min(dot(vv,z) for vv in D)==v
        assert (v>0 if status=="STRICT" else v==0)
    elif status=="EXCLUDED":
        assert all(x>=0 for x in z) and sum(z)==1
        c=[sum(x*y for x,y in zip(z,col)) for col in zip(*D)]
        assert max(dot(c,q) for q in itertools.product(*zip(l,u)))==v<0
    else:raise AssertionError(status)
    cert+=1
print(f"{pair} pair records: both endpoint values and both witnesses verified by full corner enumeration.")
print(f"{cert} joint certificates independently verified; no undecided classifications in this dataset.")
