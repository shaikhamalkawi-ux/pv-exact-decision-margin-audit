"""Exact support-reweighting certificate. Original code CC0.
Input values and masses are rational; radii are total variation (half L1).
The extremum is attained by moving mass from largest costs to a minimum.
"""
from fractions import Fraction as F
from collections import Counter

def tv_lower(values,masses,radius):
    v=list(map(F,values)); p=list(map(F,masses)); r=F(radius)
    assert len(v)==len(p)>0 and sum(p)==1 and min(p)>=0 and 0<=r<=1
    m=min(v); j=v.index(m); q=p.copy()
    z=sum(x*w for x,w in zip(v,p))
    for i in sorted(range(len(v)), key=lambda i:v[i],reverse=True):
        if v[i]<=m or r<=0: break
        a=min(r,q[i]); q[i]-=a; q[j]+=a; r-=a; z-=a*(v[i]-m)
    assert sum(q)==1
    return z,q

def tv_upper(values,masses,radius):
    z,q=tv_lower([-F(x) for x in values],masses,radius)
    return -z,q

def first_loss(values,masses,eps=0):
    """Exact minimum TV radius allowing a nonpositive margin, or None."""
    v=list(map(F,values));p=list(map(F,masses));e=F(eps)
    z=sum(a*b for a,b in zip(v,p))-e
    if z<=0:return F(0)
    m=min(v);r=F(0)
    for i in sorted(range(len(v)),key=lambda i:v[i],reverse=True):
        gap=v[i]-m
        if gap<=0:break
        a=p[i]; improvement=a*gap
        if z<=improvement:return r+z/gap
        z-=improvement;r+=a
    return None

def compressed(rows,scale):
    c=Counter(rows);n=sum(c.values());keys=sorted(c)
    return [F(k,scale) for k in keys],[F(c[k],n) for k in keys]
