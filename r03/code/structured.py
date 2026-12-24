"""Exact shared-regime decision bounds. Python fractions; no numerical optimizer."""
from fractions import Fraction as F
from itertools import product
from exact import extremum, dot

def endpoints(X,eps,p):
    eps=F(eps);assert 0<=eps<=1 and p in (1,2,3)
    return (tuple(tuple(tuple(max(F(0),x-eps)**p for x in s) for s in a) for a in X),
            tuple(tuple(tuple(min(F(1),x+eps)**p for x in s) for s in a) for a in X))

def differences(X,eps,p,i=0,k=1):
    L,H=endpoints(X,eps,p)
    return (tuple(tuple(a-b for a,b in zip(L[i][j],H[k][j])) for j in range(2)),
            tuple(tuple(a-b for a,b in zip(H[i][j],L[k][j])) for j in range(2)))

def weights(w,rho):
    rho=F(rho);assert 0<=rho<1 and all(x>0 for x in w)
    return tuple(x*(1-rho) for x in w),tuple(x*(1+rho) for x in w)

def combined(d,alpha):
    return tuple(alpha*a+(1-alpha)*b for a,b in zip(*d))

def bounds(X,w,rho,eps,p,alpha_lo,alpha_hi,i=0,k=1):
    """Sharp lower/upper margin and attaining alpha, unnormalized q."""
    alpha_lo,alpha_hi=F(alpha_lo),F(alpha_hi)
    assert 0<=alpha_lo<=alpha_hi<=1
    l,u=weights(w,rho);dlo,dhi=differences(X,eps,p,i,k)
    lo=[];hi=[]
    for a in sorted(set((alpha_lo,alpha_hi))):
        lv,lq=extremum(combined(dlo,a),l,u);hv,hq=extremum(combined(dhi,a),l,u,True)
        lo.append((lv,a,lq));hi.append((hv,a,hq))
    return min(lo,key=lambda x:x[0]),max(hi,key=lambda x:x[0])

def box_relaxation(X,w,rho,eps,p,alpha,i=0,k=1):
    """R02 independent cell weights, fixed nominal stress share, same rho.
    Contains the shared regime weights, though group marginal can move.
    """
    alpha=F(alpha);l,u=weights(w,rho);dlo,dhi=differences(X,eps,p,i,k)
    L=tuple(s*x for s in (alpha,1-alpha) for x in l)
    U=tuple(s*x for s in (alpha,1-alpha) for x in u)
    # extrema on active coordinates; zero weights excluded for a=0/1.
    D1=tuple(z for row in dlo for z in row);D2=tuple(z for row in dhi for z in row)
    active=[j for j,x in enumerate(U) if x>0]
    ls=tuple(L[j] for j in active);us=tuple(U[j] for j in active)
    return extremum(tuple(D1[j] for j in active),ls,us)[0],extremum(tuple(D2[j] for j in active),ls,us,True)[0]

def margin_lines(d,w,rho):
    """Each normalized corner margin is affine in alpha: slope, intercept."""
    l,u=weights(w,rho)
    for q in product(*zip(l,u)):
        den=sum(q);a=dot(d[0],q)/den;b=dot(d[1],q)/den
        yield a-b,b,q

def strict_interval(d,w,rho):
    """Intersection of exact strict affine inequalities in [0,1].
    None = empty; otherwise (lo,hi,lo_closed,hi_closed).
    """
    lo,hi=F(0),F(1);lc=hc=True
    for m,b,_ in margin_lines(d,w,rho):
        if m==0:
            if b<=0:return None
            continue
        z=-b/m
        if m>0:
            if z>lo:lo,lc=z,False
            elif z==lo:lc=False
        else:
            if z<hi:hi,hc=z,False
            elif z==hi:hc=False
        if lo>hi or (lo==hi and not(lc and hc)):return None
    return lo,hi,lc,hc

def intervals(X,w,rho,eps,p):
    dlo,dhi=differences(X,eps,p)
    return strict_interval(dlo,w,rho),strict_interval(tuple(tuple(-x for x in row) for row in dhi),w,rho)

def group_relaxation(X,w,rho,eps,p,alpha,i=0,k=1):
    """Same fixed alpha, but dust and heat have independent normalized regime weights."""
    alpha=F(alpha);l,u=weights(w,rho);dl,dh=differences(X,eps,p,i,k)
    L=[extremum(row,l,u)[0] for row in dl];H=[extremum(row,l,u,True)[0] for row in dh]
    return alpha*L[0]+(1-alpha)*L[1],alpha*H[0]+(1-alpha)*H[1]
