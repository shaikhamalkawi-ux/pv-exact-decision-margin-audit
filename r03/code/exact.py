"""Conditional exact rank audit. Rational certificates, not statistical confidence."""
from fractions import Fraction as F
from itertools import product
from scipy.optimize import linprog
import numpy as np

def extremum(d,l,u,maximize=False):
    """Sort and sweep n+1 weight corners; return exact ratio and witness."""
    order=sorted(range(len(d)),key=lambda j:d[j],reverse=maximize)
    q=list(l); den=sum(q); num=sum(a*b for a,b in zip(q,d))
    best=num/den; witness=tuple(q)
    for j in order:
        delta=u[j]-l[j]; q[j]=u[j]
        num+=delta*d[j]; den+=delta
        r=num/den
        if (r>best if maximize else r<best):
            best=r; witness=tuple(q)
    return best,witness

def brute(d,l,u,maximize=False):
    vals=[sum(a*b for a,b in zip(q,d))/sum(q) for q in product(*zip(l,u))]
    return (max if maximize else min)(vals)

def state(X,w,rho,eps,p):
    rho,eps=F(rho),F(eps)
    assert 0<=rho<1 and 0<=eps<=1 and p in (1,2,3)
    assert len(w)>0 and all(v>0 for v in w)
    assert len(X)>=2 and all(len(row)==len(w) and all(0<=x<=1 for x in row) for row in X)
    low=tuple(tuple(max(F(0),x-eps)**p for x in row) for row in X)
    high=tuple(tuple(min(F(1),x+eps)**p for x in row) for row in X)
    l=tuple(x*(1-rho) for x in w); u=tuple(x*(1+rho) for x in w)
    return low,high,l,u

def diff(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))

def joint(D,l,u):
    """Maximize t s.t. Dq>=t in the original q box.
    Floating LP only proposes witnesses. Return EXACT evidence or HOLD.
    POSSIBLE means weak best (ties allowed). STRICT requires all > 0.
    """
    n=len(l); m=len(D)
    sol=linprog([0.]*n+[-1.],A_ub=np.column_stack((-np.array(D,float),np.ones(m))),
                b_ub=np.zeros(m),bounds=[(float(a),float(b)) for a,b in zip(l,u)]+[(None,None)],method="highs")
    if not sol.success:return "HOLD",None,None
    q=tuple(min(b,max(a,F(float(x)).limit_denominator(10**9))) for x,a,b in zip(sol.x[:n],l,u))
    vals=tuple(dot(d,q) for d in D)
    if min(vals)>0:return "STRICT",q,min(vals)
    if min(vals)>=0:return "WEAK",q,min(vals)
    lam=tuple(max(F(0),F(float(-x)).limit_denominator(10**9)) for x in sol.ineqlin.marginals)
    if sum(lam)>0:
        lam=tuple(x/sum(lam) for x in lam)
        c=tuple(sum(lam[k]*D[k][j] for k in range(m)) for j in range(n))
        ub=sum(x*(b if x>=0 else a) for x,a,b in zip(c,l,u))
        if ub<0:return "EXCLUDED",lam,ub
    return "HOLD",None,None

def audit(X,w,rho,eps,p):
    lo,hi,l,u=state(X,w,rho,eps,p)
    n=len(X); pairs={}
    for i in range(n):
        for k in range(i+1,n):
            a,qa=extremum(diff(lo[i],hi[k]),l,u)
            b,qb=extremum(diff(hi[i],lo[k]),l,u,True)
            pairs[i,k]=(a,b,qa,qb)
            pairs[k,i]=(-b,-a,qb,qa)
    robust=[i for i in range(n) if all(pairs[i,k][0]>0 for k in range(n) if k!=i)]
    possible=[i for i in range(n) if all(pairs[i,k][1]>=0 for k in range(n) if k!=i)]
    status={}
    for i in range(n):
        rivals=[k for k in range(n) if k!=i]
        if i not in possible:
            k=next(k for k in rivals if pairs[i,k][1]<0)
            lam=tuple(F(int(h==k)) for h in rivals)
            d=diff(hi[i],lo[k]); ub=sum(x*(b if x>=0 else a) for x,a,b in zip(d,l,u))
            status[i]=("EXCLUDED",lam,ub)
        else: status[i]=joint([diff(hi[i],lo[k]) for k in rivals],l,u)
    return pairs,robust,possible,status
