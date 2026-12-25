"""Cross-language exact public synthetic fixture regression."""
import random,json,subprocess
from fractions import Fraction as F
from tv_certificate import tv_lower,tv_upper,first_loss
rng=random.Random(4106); cases=[]; expected=[]
for _ in range(120):
    n=rng.randint(2,20); w=[rng.randint(0,10) for i in range(n)]
    if not sum(w): w[0]=1
    p=[F(x,sum(w)) for x in w]; v=[F(rng.randint(-50,100),100) for i in range(n)]
    r=F(rng.randint(0,100),100); e=F(rng.randint(0,20),100)
    l,q=tv_lower(v,p,r); h,s=tv_upper(v,p,r); fl=first_loss(v,p,e)
    cases.append([[str(x) for x in v],[str(x) for x in p],str(r),str(e)])
    expected.append([str(l),str(h),str(fl) if fl is not None else None])
js="""const T=require('./tv_browser.js'),F=T.Q.parse;let a=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(a.map(([v,p,r,e])=>{v=v.map(F);p=p.map(F);return [T.lower(v,p,F(r)).value.str(),T.upper(v,p,F(r)).value.str(),T.firstLoss(v,p,F(e))?.str()??null]})))"""
got=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(cases).encode()))
assert got==expected
print('240 exact browser/Python endpoints and 120 first-loss comparisons passed.')
