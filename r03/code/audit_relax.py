from run_structured import *
from structured import group_relaxation
from collections import Counter
# independent-group relaxation, keeps alpha fixed and changes only sharing of regime weights
out=[];rec=0;different=0
with (OUT/"relaxation.csv").open() as f:
 for row in csv.DictReader(f):
    p=int(row["p"]);r,e,a=map(F,(row["rho"],row["epsilon"],row["alpha"]))
    sl,su=map(F,(row["shared_lower"],row["shared_upper"]))
    lo,hi=group_relaxation(X,W,r,e,p,a)
    assert lo<=sl<=su<=hi
    shared=decision(sl,su);g=decision(lo,hi)
    rec+=shared!="ABSTAIN" and g=="ABSTAIN"
    different+=lo<sl or hi>su
    out.append([p,str(r),str(e),str(a),str(sl),str(su),str(lo),str(hi),shared,g])
write("group_relaxation.csv",["p","rho","epsilon","alpha","shared_lower","shared_upper","group_lower","group_upper","shared_status","group_status"],out)
d={"settings":len(out),"strictly_looser_group_bounds":different,"recovered_shared_guarantees":rec,"group_status":dict(Counter(r[-1] for r in out))}
(OUT/"group_relaxation_summary.json").write_text(json.dumps(d,indent=2)+"\n");print(json.dumps(d,indent=2))
for row in out:
 if row[-2]!="ABSTAIN" and row[-1]=="ABSTAIN":print(row)
