"""Declared half-last-printed-digit scenario (not a reported error bar)."""
from madinah import *
from structured import *
from pathlib import Path
import csv
RAW=((("8.09","6.39","6.36","6.11"),("9","19.24","20.6","15.5")),(("10.21","5.90","3.57","1.65"),("21","27.75","17.47","14.37")))
def radius(s):
    n=len(s.split(".")[1]) if "." in s else 0
    return F(1,2*100*10**n)
E=tuple(tuple(tuple(radius(v) for v in g) for g in a) for a in RAW)
def display_diffs(p):
    L=tuple(tuple(tuple(max(F(0),v-e)**p for v,e in zip(row,err)) for row,err in zip(a,ea)) for a,ea in zip(X,E))
    H=tuple(tuple(tuple(min(F(1),v+e)**p for v,e in zip(row,err)) for row,err in zip(a,ea)) for a,ea in zip(X,E))
    return tuple(tuple(a-b for a,b in zip(L[0][g],H[1][g])) for g in range(2)),tuple(tuple(a-b for a,b in zip(H[0][g],L[1][g])) for g in range(2))
def main():
    results=[]
    for p,r,a in product((1,2,3),map(F,("0",".1",".2",".3",".4",".5")),[F(j,20) for j in range(21)]):
        dl,dh=display_diffs(p);l,u=weights(W,r)
        lo=extremum(combined(dl,a),l,u)[0];hi=extremum(combined(dh,a),l,u,True)[0]
        assert lo==min(dot(combined(dl,a),q)/sum(q) for q in product(*zip(l,u)))
        assert hi==max(dot(combined(dh,a),q)/sum(q) for q in product(*zip(l,u)))
        results.append([p,str(r),str(a),str(lo),str(hi),"MONO" if lo>0 else "POLY" if hi<0 else "ABSTAIN"])
    with (Path(__file__).resolve().parent.parent/"results"/"precision_sensitivity.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["p","rho","alpha","lower","upper","status"]);w.writerows(results)
    from collections import Counter
    print("Half-last-printed-digit sensitivity: "+str(len(results))+" cases, "+str(2*len(results))+" oracle endpoints; "+str(Counter(x[-1] for x in results)))
    for x in results:
        if x[:3]==[1,"1/5","3/5"]:print("Worked scenario",x,"decimal",float(F(x[3])),float(F(x[4])))
if __name__=="__main__":main()
