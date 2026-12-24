// Original CC0 exact BigInt arithmetic for independent bounded inputs.
const gcd=(a,b)=>b?gcd(b,a%b):(a<0n?-a:a);
class R{
 constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(!d)throw Error("Zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);this.n=n/g;this.d=d/g}
 static parse(x){const [a,b]=String(x).split("/");return new R(a,b??1)}
 add(b){return new R(this.n*b.d+b.n*this.d,this.d*b.d)}
 sub(b){return new R(this.n*b.d-b.n*this.d,this.d*b.d)}
 mul(b){return new R(this.n*b.n,this.d*b.d)}
 div(b){return new R(this.n*b.d,this.d*b.n)}
 cmp(b){const d=this.n*b.d-b.n*this.d;return d<0n?-1:d>0n?1:0}
 pow(p){return new R(this.n**BigInt(p),this.d**BigInt(p))}
 num(){return Number(this.n)/Number(this.d)}
 str(){return this.d===1n?String(this.n):this.n+"/"+this.d}
}
const zero=new R(0),one=new R(1),min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b,sum=a=>a.reduce((x,y)=>x.add(y),zero);
function ext(d,l,u,upper=false){
 const order=d.map((_,i)=>i).sort((i,j)=>(upper?-1:1)*d[i].cmp(d[j]));
 let q=l.slice(),best=sum(d.map((x,i)=>x.mul(q[i]))).div(sum(q)),w=q.slice();
 for(const j of order){q[j]=u[j];const z=sum(d.map((x,i)=>x.mul(q[i]))).div(sum(q));if(upper?z.cmp(best)>0:z.cmp(best)<0){best=z;w=q.slice()}}
 return [best,w];
}
function audit(data,rho,eps,p){
 const X=data.X.map(row=>row.map(R.parse)),w=data.w.map(R.parse);
 const l=w.map(x=>x.mul(one.sub(rho))),u=w.map(x=>x.mul(one.add(rho)));
 const L=X.map(row=>row.map(x=>max(zero,x.sub(eps)).pow(p))),H=X.map(row=>row.map(x=>min(one,x.add(eps)).pow(p)));
 return X.map((row,i)=>{const pairs=X.flatMap((_,k)=>i===k?[]:[{rival:k,lower:ext(L[i].map((x,j)=>x.sub(H[k][j])),l,u)[0],upper:ext(H[i].map((x,j)=>x.sub(L[k][j])),l,u,true)[0]}]);return {name:data.names[i],pairs,nominal:sum(row.map((x,j)=>x.pow(p).mul(w[j]))).div(sum(w)),guaranteed:pairs.every(x=>x.lower.cmp(zero)>0),notExcluded:pairs.every(x=>x.upper.cmp(zero)>=0),margin:pairs.reduce((a,b)=>min(a,b.lower),one)}});
}


// R03 shared regime: common band weights for dust and thermal criteria.
function structInputs(data,rho,eps,p){
 const X=data.X.map(a=>a.map(row=>row.map(R.parse))),w=data.w.map(R.parse);
 const l=w.map(x=>x.mul(one.sub(rho))),u=w.map(x=>x.mul(one.add(rho)));
 const L=X.map(a=>a.map(row=>row.map(x=>max(zero,x.sub(eps)).pow(p))));
 const H=X.map(a=>a.map(row=>row.map(x=>min(one,x.add(eps)).pow(p))));
 const dl=L[0].map((row,g)=>row.map((x,j)=>x.sub(H[1][g][j])));
 const dh=H[0].map((row,g)=>row.map((x,j)=>x.sub(L[1][g][j])));
 return {X,w,l,u,dl,dh};
}
const combine=(d,a)=>d[0].map((x,j)=>a.mul(x).add(one.sub(a).mul(d[1][j])));
function structAudit(data,rho,eps,p,al,ah){
 const {X,w,l,u,dl,dh}=structInputs(data,rho,eps,p);
 let low=null,high=null;
 for(const a of [al,ah]){const [v,q]=ext(combine(dl,a),l,u),[z,t]=ext(combine(dh,a),l,u,true);
 if(!low||v.cmp(low.value)<0)low={value:v,alpha:a,q};if(!high||z.cmp(high.value)>0)high={value:z,alpha:a,q:t};}
 return {low,high,status:low.value.cmp(zero)>0?"MONO":high.value.cmp(zero)<0?"POLY":"ABSTAIN"};
}
function strictInterval(d,l,u){
 let lo=zero,hi=one,lc=true,hc=true;
 for(let m=0;m<2**l.length;m++){
  const q=l.map((x,j)=>(m&(1<<j))?u[j]:x);
  const v=sum(d[0].map((x,j)=>x.mul(q[j]))),b=sum(d[1].map((x,j)=>x.mul(q[j]))),s=v.sub(b);
  if(s.cmp(zero)===0){if(b.cmp(zero)<=0)return null;continue}
  const z=zero.sub(b).div(s);
  if(s.cmp(zero)>0){if(z.cmp(lo)>0){lo=z;lc=false}else if(z.cmp(lo)===0)lc=false}
  else {if(z.cmp(hi)<0){hi=z;hc=false}else if(z.cmp(hi)===0)hc=false}
  if(lo.cmp(hi)>0||(lo.cmp(hi)===0&&!(lc&&hc)))return null;
 }
 return {lo,hi,lc,hc};
}
function structIntervals(data,rho,eps,p){const {l,u,dl,dh}=structInputs(data,rho,eps,p);return [strictInterval(dl,l,u),strictInterval(dh.map(row=>row.map(x=>zero.sub(x))),l,u)]}
function flatRelax(data,rho,eps,p,a){
 const {l,u,dl,dh}=structInputs(data,rho,eps,p),s=[a,one.sub(a)];
 const lv=[],uv=[],dlo=[],dhi=[];
 for(let g=0;g<2;g++){if(s[g].cmp(zero)===0)continue;for(let j=0;j<l.length;j++){lv.push(l[j].mul(s[g]));uv.push(u[j].mul(s[g]));dlo.push(dl[g][j]);dhi.push(dh[g][j])}}
 return [ext(dlo,lv,uv)[0],ext(dhi,lv,uv,true)[0]];
}
if(typeof module!=="undefined")module.exports={R,audit,structAudit,structIntervals,flatRelax};
