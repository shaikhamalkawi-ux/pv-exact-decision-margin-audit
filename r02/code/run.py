"""Run reproducible experiments; CSV files retain exact rational certificates."""
from data import CASES
from exact import *
from pathlib import Path
import csv,json
from collections import Counter
OUT=Path(__file__).resolve().parent.parent/"results"
OUT.mkdir(exist_ok=True)
def csvwrite(name,fields,rows):
    with (OUT/name).open("w",newline="") as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)
def fmt(a):return "" if a is None else str(a)
def vec(a):return "" if a is None else ";".join(map(str,a))
def run():
    grids=[];pairrows=[];certs=[];nom=[];threshold=[];mc=[];comparison=[];summ={}
    from itertools import product
    for case,(names,criteria,X,w) in CASES.items():
        if case=="counterexample":settings=[(1,F(1,2),F(0))]
        else:settings=product((1,2,3),list(map(F,["0",".1",".2",".3",".4",".5"] if case=="parent" else ["0",".2",".4"])),list(map(F,["0",".005",".01",".02",".03",".05",".10"] if case=="parent" else ["0",".005",".01",".02",".05"])))
        count=Counter()
        for p,r,e in settings:
            pairs,rob,poss,st=audit(X,w,r,e,p)
            count["settings"]+=1;count["guaranteed_settings"]+=bool(rob)
            count["pairwise_not_excluded"]+=len(poss)
            count["joint_possible"]+=sum(s in ("STRICT","WEAK") for s,_,_ in st.values())
            count["joint_excluded"]+=sum(s=="EXCLUDED" for s,_,_ in st.values())
            count["joint_hold"]+=sum(s=="HOLD" for s,_,_ in st.values())
            count["pairwise_false_candidates"]+=sum(i in poss and s=="EXCLUDED" for i,(s,_,_) in st.items())
            top=max(range(len(X)),key=lambda i:sum(a*b**p for a,b in zip(w,X[i])))
            lower=min(pairs[top,k][0] for k in range(len(X)) if k!=top)
            grids.append([case,p,str(r),str(e),names[top],float(lower),str(lower),";".join(names[i] for i in rob),";".join(names[i] for i in poss),";".join(names[i] for i,(s,_,_) in st.items() if s in ("STRICT","WEAK")),";".join(names[i] for i,(s,_,_) in st.items() if s=="HOLD")])
            for (i,k),(a,b,qa,qb) in pairs.items():
                if i<k:pairrows.append([case,p,str(r),str(e),names[i],names[k],str(a),str(b),float(a),float(b),vec(qa),vec(qb)])
            for i,(s,z,v) in st.items():
                certs.append([case,p,str(r),str(e),names[i],s,vec(z),fmt(v)])
        summ[case]=dict(count)
        for p in (1,2,3):
            scores=[sum(a*b**p for a,b in zip(w,row))/sum(w) for row in X]
            for i in range(len(X)):nom.append([case,p,names[i],str(scores[i]),float(scores[i])])
        if case=="counterexample":continue
        for p in (1,2,3):
            top=max(range(len(X)),key=lambda i:sum(a*b**p for a,b in zip(w,X[i])))
            for rho in map(F,["0",".1",".2",".3",".4",".5"] if case=="parent" else ["0",".2",".4"]):
                def margin(e):
                    lo,hi,l,u=state(X,w,rho,e,p)
                    return min(extremum(diff(lo[top],hi[k]),l,u)[0] for k in range(len(X)) if k!=top)
                if margin(0)<=0:a=b=F(0);status="NO_STRICT_AT_ZERO"
                else:
                    a,b=F(0),F(1)
                    for _ in range(20):
                        mid=(a+b)/2
                        if margin(mid)>0:a=mid
                        else:b=mid
                    status="BRACKET"
                threshold.append([case,p,str(rho),names[top],float(a),float(b),str(a),str(b),status])
    # Monte Carlo: explicit law, independently sampled uniform clipped scores and q.
    names,_,X,w=CASES["parent"]; X=np.array(X,float);w=np.array(w,float)
    rho=.2
    for e in (0.01,.016,.02,.03,.05,.10):
      for seed,N in [(131,1000),(132,100000),(133,100000)]:
        rng=np.random.default_rng(seed)
        q=rng.uniform(w*(1-rho),w*(1+rho),size=(N,len(w)))
        q/=q.sum(axis=1,keepdims=True)
        xx=rng.uniform(np.maximum(0,X-e),np.minimum(1,X+e),size=(N,*X.shape))
        for p in (1,2,3):
          vals=np.einsum("nj,nij->ni",q,xx**p)
          wins=np.argmax(vals,axis=1);counts=np.bincount(wins,minlength=3)
          gap=vals[:,2]-np.max(vals[:,:2],axis=1)
          pairs,_,_,_=audit(CASES["parent"][2],CASES["parent"][3],F("0.2"),F(str(e)),p)
          exact=min(pairs[2,k][0] for k in (0,1))
          mc.append([p,rho,e,seed,N,*counts,float(gap.min()),float(exact)])
    # Standard baselines with documented formulas (not asserted parent replication).
    names,_,X,w=CASES["parent"];X=np.array(X,float);w=np.array(w,float)
    wsm=X@w
    Z=X/np.linalg.norm(X,axis=0)*w;dplus=np.linalg.norm(Z-Z.max(axis=0),axis=1);dminus=np.linalg.norm(Z-Z.min(axis=0),axis=1);topsis=dminus/(dplus+dminus)
    regret=(X.max(axis=0)-X)/(X.max(axis=0)-X.min(axis=0))*w
    S=regret.sum(axis=1);R=regret.max(axis=1);Q=.5*(S-S.min())/(S.max()-S.min())+.5*(R-R.min())/(R.max()-R.min())
    for meth,val,direction in [("WSM",wsm,"larger"),("TOPSIS",topsis,"larger"),("VIKOR",Q,"smaller")]:
      for i in range(3):comparison.append([meth,names[i],float(val[i]),direction])
    csvwrite("grid.csv",["case","p","rho","epsilon","nominal_best","nominal_best_worst_margin","margin_exact","guaranteed","pairwise_not_excluded","joint_possible","hold"],grids)
    csvwrite("pair_bounds.csv",["case","p","rho","epsilon","A","B","lower","upper","lower_float","upper_float","q_lower","q_upper"],pairrows)
    csvwrite("joint_certificates.csv",["case","p","rho","epsilon","candidate","status","q_or_lambda","exact_value"],certs)
    csvwrite("nominal.csv",["case","p","candidate","score_exact","score"],nom)
    csvwrite("thresholds.csv",["case","p","rho","candidate","low","high","low_exact","high_exact","status"],threshold)
    csvwrite("monte_carlo.csv",["p","rho","epsilon","seed","N","PERC","TOPCon","HJT","sample_min_HJT_margin","exact_lower_HJT_margin"],mc)
    csvwrite("comparison.csv",["method","candidate","score","direction"],comparison)
    (OUT/"summary.json").write_text(json.dumps(summ,indent=2)+"\n")
    print(json.dumps(summ,indent=2))
if __name__=="__main__":run()
