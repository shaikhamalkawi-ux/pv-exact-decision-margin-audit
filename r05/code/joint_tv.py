"""TV joint lead: exact optimization formulation; numerical HiGHS witnesses.
CC0 original code. Rows are matched contexts, columns alternative scores."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import eye,hstack,vstack,csr_matrix
def joint_lead(scores,p,candidate,cap=None):
    X=np.asarray(scores,float); p=np.asarray(p,float); n,k=X.shape
    assert n==len(p) and np.all(np.isfinite(X)) and np.all(p>=0) and abs(p.sum()-1)<1e-10
    dif=(X[:,candidate,None]-X[:,np.arange(k)!=candidate]).T
    if cap is None:
        # Equivalent donor/receiver formulation, only k linear constraints.
        # q=p-a+b, 0<=a<=p, b>=0, sum a=sum b; minimizing sum a
        # removes all simultaneous donor/receiver mass at optimum.
        aeq=np.r_[np.ones(n),-np.ones(n)][None,:]
        r=linprog(np.r_[np.ones(n),np.zeros(n)],A_ub=np.hstack([dif,-dif]),b_ub=dif@p,A_eq=aeq,b_eq=[0],bounds=list(zip(np.zeros(n),p))+[(0,None)]*n,method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
        if r.status==2:return None,None
        if not r.success:raise RuntimeError(r.message)
        q=p-r.x[:n]+r.x[n:];tv=np.abs(q-p).sum()/2
        assert abs(tv-r.fun)<1e-7 and abs(q.sum()-1)<1e-7 and (dif@q).min()>=-1e-7 and (q>=-1e-9).all()
        return tv,q
    I=eye(n,format='csr'); Z=csr_matrix((n,n))
    A=vstack([hstack([I,-I]),hstack([-I,-I]),hstack([-csr_matrix(dif),csr_matrix((k-1,n))])],format='csr')
    b=np.r_[p,-p,np.zeros(k-1)]
    eq=csr_matrix(np.r_[np.ones(n),np.zeros(n)][None,:])
    bounds=list(zip(np.zeros(n),np.ones(n) if cap is None else np.minimum(1,np.asarray(cap))))+[(0,None)]*n
    r=linprog(np.r_[np.zeros(n),np.ones(n)/2],A_ub=A,b_ub=b,A_eq=eq,b_eq=[1],bounds=bounds,method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
    if r.status==2:return None,None
    if not r.success:raise RuntimeError(r.message)
    q=r.x[:n]; tv=np.abs(q-p).sum()/2
    assert abs(tv-r.fun)<1e-7 and abs(q.sum()-1)<1e-7 and (dif@q).min()>=-1e-7 and (q>=-1e-9).all()
    return tv,q
def pair_loss(d,p,cap=None):
    """Floating check; exact uncapped certificates generated separately."""
    # candidate's contrast is -d so candidate can lead at E_q[d]<=0.
    return joint_lead(np.stack([-np.asarray(d),np.zeros(len(d))],axis=1),p,0,cap)
def strict_example():
    X=np.array([[2,3,3],[2,0,3],[2,3,0]],float);p=np.array([.8,.1,.1])
    r,q=joint_lead(X,p,0)
    pairs=[joint_lead(X[:,[0,j]],p,0)[0] for j in (1,2)]
    assert np.allclose(pairs,[7/30,7/30]) and abs(r-7/15)<1e-9 and np.allclose(q,[1/3]*3)
    return {'p':p.tolist(),'scores':X.tolist(),'pair':pairs,'joint':r,'witness':q.tolist()}
if __name__=='__main__':print(strict_example())
