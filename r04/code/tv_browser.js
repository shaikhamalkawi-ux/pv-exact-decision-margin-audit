// CC0 exact rational TV certificate; standalone UMD export for browser/Node.
(function(root){
class Q{
 constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(d===0n)throw Error('Zero denominator');if(d<0n){n=-n;d=-d}let a=n<0n?-n:n,b=d;while(b){[a,b]=[b,a%b]}this.n=n/a;this.d=d/a;}
 static parse(v){const x=String(v).trim();if(x.includes('/')){if(!/^-?\d+\/-?\d+$/.test(x))throw Error('Invalid fraction: '+x);let [a,b]=x.split('/');return new Q(a,b)}if(!/^-?\d+(\.\d+)?$/.test(x))throw Error('Use a decimal or fraction: '+x);let [a,b='']=x.split('.');return new Q(BigInt(a+b),10n**BigInt(b.length))}
 add(b){return new Q(this.n*b.d+b.n*this.d,this.d*b.d)}sub(b){return new Q(this.n*b.d-b.n*this.d,this.d*b.d)}mul(b){return new Q(this.n*b.n,this.d*b.d)}div(b){return new Q(this.n*b.d,this.d*b.n)}cmp(b){let z=this.n*b.d-b.n*this.d;return z<0n?-1:z>0n?1:0}str(){return this.d===1n?String(this.n):this.n+'/'+this.d}num(){return Number(this.n)/Number(this.d)}
}
const z=new Q(0),o=new Q(1),sum=x=>x.reduce((a,b)=>a.add(b),z),min=(a,b)=>a.cmp(b)<0?a:b;
function lower(v,p,r){let m=v.reduce(min),j=v.findIndex(x=>x.cmp(m)===0),q=p.slice(),value=sum(v.map((x,i)=>x.mul(p[i])));for(const i of v.map((_,i)=>i).sort((i,j)=>v[j].cmp(v[i]))){if(r.cmp(z)<=0||v[i].cmp(m)<=0)break;let a=min(q[i],r);q[i]=q[i].sub(a);q[j]=q[j].add(a);r=r.sub(a);value=value.sub(a.mul(v[i].sub(m)))}return {value,q}}
function upper(v,p,r){let a=lower(v.map(x=>z.sub(x)),p,r);return {value:z.sub(a.value),q:a.q}}
function firstLoss(v,p,e){let value=sum(v.map((x,i)=>x.mul(p[i]))).sub(e);if(value.cmp(z)<=0)return z;let m=v.reduce(min),r=z;for(const i of v.map((_,i)=>i).sort((i,j)=>v[j].cmp(v[i]))){let gap=v[i].sub(m);if(gap.cmp(z)<=0)break;let gain=p[i].mul(gap);if(value.cmp(gain)<=0)return r.add(value.div(gap));value=value.sub(gain);r=r.add(p[i])}return null}
const api={Q,lower,upper,firstLoss,sum,z,o};if(typeof module!=='undefined')module.exports=api;else root.TV=api;
})(typeof window==='undefined'?this:window);
