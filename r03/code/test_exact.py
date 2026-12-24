import unittest,random
from fractions import Fraction as F
from exact import *
from data import CASES

class CertificateTests(unittest.TestCase):
 def test_random_corner_equivalence(self):
    rng=random.Random(131)
    for _ in range(1000):
        n=rng.randrange(1,9); d=[F(rng.randint(-20,20),17) for i in range(n)]
        l=[F(rng.randint(1,9),13) for i in range(n)]
        u=[a+F(rng.randint(0,10),7) for a in l]
        for m in (False, True):
            v,q=extremum(d,l,u,m)
            self.assertEqual(v,brute(d,l,u,m))
            self.assertEqual(v,dot(q,d)/sum(q))
 def test_counterexample(self):
    _,_,X,w=CASES["counterexample"]
    pairs,rob,poss,st=audit(X,w,F(1,2),0,1)
    self.assertIn(0,poss);self.assertEqual(st[0][0],"EXCLUDED")
    self.assertEqual(st[0][2],F(-1,20))
 def test_tie(self):
    X=((F(1,2),),(F(1,2),))
    _,rob,poss,st=audit(X,(F(1),),0,0,1)
    self.assertFalse(rob);self.assertEqual(poss,[0,1]);self.assertTrue(all(x[0]=="WEAK" for x in st.values()))
 def test_all_cases(self):
    for name,(names,cr,X,w) in CASES.items():
      for p in (1,2,3):
       for r,e in ((0,0),(F(1,5),F(1,100)),(F(1,2),F(1,10))):
        pairs,rob,poss,st=audit(X,w,r,e,p)
        lo,hi,l,u=state(X,w,r,e,p)
        for (i,k),(a,b,qa,qb) in pairs.items():
            self.assertLessEqual(a,b); self.assertEqual(a,-pairs[k,i][1])
            self.assertEqual(a,brute(diff(lo[i],hi[k]),l,u))
            self.assertEqual(b,brute(diff(hi[i],lo[k]),l,u,True))
        for i,(s,z,v) in st.items():
            D=[diff(hi[i],lo[k]) for k in range(len(X)) if k!=i]
            if s in ("STRICT","WEAK"):
                self.assertTrue(all(a<=q<=b for a,q,b in zip(l,z,u)))
                self.assertEqual(min(dot(d,z) for d in D),v)
                self.assertGreaterEqual(v,0)
            elif s=="EXCLUDED":
                self.assertEqual(sum(z),1);self.assertTrue(all(x>=0 for x in z))
                c=[sum(z[k]*D[k][j] for k in range(len(D))) for j in range(len(w))]
                self.assertEqual(v,sum(x*(b if x>=0 else a) for x,a,b in zip(c,l,u)))
                self.assertLess(v,0)
            else: self.assertEqual(s,"HOLD")
if __name__=="__main__":unittest.main(verbosity=2)
