"""Exact two-level TV certificates. Original implementation CC0.
Group and conditional ambiguity sets are separate; q_{gi}=q_g c_{gi}.
"""
from fractions import Fraction as F
from bisect import bisect_right
from tv_certificate import tv_lower,tv_upper,first_loss
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def tv(x,y):return sum(abs(a-b) for a,b in zip(x,y))/2
class Profile:
    """Sorted lower exposure sweep with exact prefix sums, O(log n) per radius."""
    def __init__(self,d,p):
        self.d=list(map(F,d));self.p=list(map(F,p))
        assert len(self.d)==len(self.p)>0 and min(self.p)>=0 and sum(self.p)==1
        self.mean=dot(self.d,self.p);self.low=min(self.d)
        self.r=[F(0)];self.loss=[F(0)]; self.g=[]
        for d,p in sorted(zip(self.d,self.p),reverse=True):
            if d==self.low or p==0:continue
            self.g.append(d-self.low)
            self.r.append(self.r[-1]+p);self.loss.append(self.loss[-1]+p*(d-self.low))
    def lower(self,r):
        r=F(r);assert 0<=r<=1
        j=bisect_right(self.r,r)-1
        return self.mean-self.loss[j]-(r-self.r[j])*self.g[j] if j<len(self.g) else self.low
class PairProfile:
    def __init__(self,d,p):self.lo=Profile(d,p);self.hi=Profile([-F(x) for x in d],p)
    def bounds(self,r):return self.lo.lower(r),-self.hi.lower(r)
def group_profiles(groups):
    return [PairProfile(d,c) for d,c in groups]
def nested(groups,P,r,s,eps=0):
    """Exact bounds, outer attaining masses, conditional attaining masses."""
    r,s,e=F(r),F(s),F(eps)
    assert 0<=s<=1 and e>=0
    lows,highs,cl,ch=[],[],[],[]
    for d,c in groups:
        l,w=tv_lower(d,c,s);h,v=tv_upper(d,c,s)
        lows.append(l);highs.append(h);cl.append(w);ch.append(v)
    l,ql=tv_lower(lows,P,r);h,qh=tv_upper(highs,P,r)
    return l-e,h+e,ql,qh,cl,ch
def eval_profile(profiles,P,r,s,e=0):
    bounds=[p.bounds(s) for p in profiles];l,h=zip(*bounds)
    return tv_lower(l,P,r)[0]-e,tv_upper(h,P,r)[0]+e
def status(l,h):
    return 'A' if l>0 else 'B' if h<0 else 'ABSTAIN'
def flatten(groups,P):
    return [x for values,_ in groups for x in values],[p*q for p,(_,c) in zip(P,groups) for q in c]
