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
if(typeof module!=="undefined")module.exports={R,audit};
