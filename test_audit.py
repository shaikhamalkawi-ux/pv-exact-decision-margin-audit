from audit import *
import unittest,random
class TestAudit(unittest.TestCase):
 def test_zero(self):
    for p,i,k in product((1,2,3),range(3),range(3)):
      if i==k: continue
      a,b,_,_=bounds(i,k,0,0,p)
      expect=sum(w*(x**p-y**p) for w,x,y in zip(W,X[i],X[k]))
      self.assertEqual(a,expect);self.assertEqual(b,expect)
 def test_symmetry(self):
    for p,rho,eps,i,k in product((1,2,3),("0","0.2","0.4"),("0","0.01","0.1"),range(3),range(3)):
      if i==k:continue
      a,b,_,_=bounds(i,k,rho,eps,p);c,d,_,_=bounds(k,i,rho,eps,p)
      self.assertEqual(a,-d);self.assertEqual(b,-c)
 def test_nested(self):
    for p,i,k in product((1,2,3),range(3),range(3)):
      if i==k:continue
      a,b,_,_=bounds(i,k,"0.1","0.01",p)
      c,d,_,_=bounds(i,k,"0.3","0.1",p)
      self.assertLessEqual(c,a);self.assertGreaterEqual(d,b)
 def test_witness_and_interiors(self):
    rng=random.Random(131)
    for p,i,k in product((1,2,3),range(3),range(3)):
      if i==k:continue
      rho=F("0.2");eps=F("0.03")
      lo,hi,ls,hs=bounds(i,k,rho,eps,p)
      for lower,s,target in [(True,ls,lo),(False,hs,hi)]:
        q=[w*(1+sgn*rho) for w,sgn in zip(W,s)]
        a=[max(F(0),x-eps) if lower else min(F(1),x+eps) for x in X[i]]
        b=[min(F(1),x+eps) if lower else max(F(0),x-eps) for x in X[k]]
        self.assertEqual(sum(w*(x**p-y**p) for w,x,y in zip(q,a,b))/sum(q),target)
      for _ in range(50):
        q=[w*(1+rho*F(rng.randint(-100,100),100)) for w in W]
        a=[max(F(0),min(F(1),x+eps*F(rng.randint(-100,100),100))) for x in X[i]]
        b=[max(F(0),min(F(1),x+eps*F(rng.randint(-100,100),100))) for x in X[k]]
        margin=sum(w*(x**p-y**p) for w,x,y in zip(q,a,b))/sum(q)
        self.assertLessEqual(lo,margin);self.assertLessEqual(margin,hi)
 def test_fail_closed(self):
    self.assertEqual(audit("0.2","0.1",1)[1],[])
    with self.assertRaises(ValueError): bounds(0,1,1,0)
if __name__=="__main__": unittest.main()
