const fs=require("fs"),assert=require("assert");
const {R,structAudit,structIntervals,flatRelax}=require("./browser_core.js");
const data=require("./madinah.json");
const lines=fs.readFileSync("../results/structured_grid.csv","utf8").trim().split(/\r?\n/).slice(1);
let n=0;
for(const row of lines){
 const [p,r,e,a,d,al,ah,lo,hi,...rest]=row.split(",");
 const result=structAudit(data,R.parse(r),R.parse(e),Number(p),R.parse(al),R.parse(ah));
 assert.equal(result.low.value.str(),lo);assert.equal(result.high.value.str(),hi);
 assert.equal(result.status,rest[rest.length-1]);n+=2;
}
function fmt(x){return x?(x.lc?"[":"(")+x.lo.str()+","+x.hi.str()+(x.hc?"]":")"):"EMPTY"}
const irows=fs.readFileSync("../results/structured_intervals.csv","utf8").trim().split(/\r?\n/).slice(1);
for(const row of irows){
 const m=row.match(/^([^,]+),([^,]+),([^,]+),(".*?"|EMPTY),(".*?"|EMPTY)$/);
 assert(m,row);const [_,p,r,e,m0,m1]=m,iv=structIntervals(data,R.parse(r),R.parse(e),Number(p));
 assert.equal(fmt(iv[0]),m0.replace(/"/g,""));assert.equal(fmt(iv[1]),m1.replace(/"/g,""));
}
let k=0;for(const row of fs.readFileSync("../results/relaxation.csv","utf8").trim().split(/\r?\n/).slice(1)){
 const [p,r,e,a,sl,su,l,h]=row.split(",");const vals=flatRelax(data,R.parse(r),R.parse(e),Number(p),R.parse(a));
 assert.equal(vals[0].str(),l);assert.equal(vals[1].str(),h);k+=2;
}
console.log(n+" exact structured endpoint comparisons; "+(irows.length*2)+" exact alpha intervals; "+k+" independent-relaxation endpoint comparisons passed.");
