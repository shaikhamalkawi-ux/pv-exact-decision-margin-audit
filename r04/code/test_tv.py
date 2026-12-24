from fractions import Fraction as F
from random import Random
import numpy as np
from scipy.optimize import linprog
from tv_certificate import tv_lower,tv_upper,first_loss
rng=Random(20261225);cnt=0
for n in range(2,13):
 for case in range(20):
  v=[F(rng.randint(-30,30),10) for _ in range(n)]
  c=[rng.randint(0,20) for _ in range(n)]
  if sum(c)==0:c[0]=1
  p=[F(x,sum(c)) for x in c];r=F(rng.randint(0,20),20)
  # Linear programming via q and t, t bounds |q-p|; separate oracle.
  I=np.eye(n); A=np.vstack([np.hstack([I,-I]),np.hstack([-I,-I]),np.hstack([np.zeros((1,n)),np.ones((1,n))])]); b=np.r_[np.array(p,float),-np.array(p,float),2*float(r)]
  for sign,fn in [(1,tv_lower),(-1,tv_upper)]:
   z,q=fn(v,p,r)
   opt=linprog(np.r_[sign*np.array(v,float),np.zeros(n)],A_ub=A,b_ub=b,A_eq=[np.r_[np.ones(n),np.zeros(n)]],b_eq=[1],bounds=[(0,None)]*(2*n),method='highs')
   assert opt.success and abs(float(z)-sign*opt.fun)<1e-8
   assert min(q)>=0 and sum(q)==1 and sum(abs(a-b) for a,b in zip(q,p))<=2*r
   assert z==sum(a*b for a,b in zip(q,v));cnt+=1
  e=F(rng.randint(0,5),10);fl=first_loss(v,p,e)
  if fl is None:assert tv_lower(v,p,1)[0]>e
  else:
   assert tv_lower(v,p,fl)[0]<=e
   if fl>0:assert tv_lower(v,p,fl-F(1,1000000000) if fl>F(1,1000000000) else F(0))[0]>e
print(f'{cnt} LP endpoint agreements plus exact rational witness checks; 220 first-loss checks.')
