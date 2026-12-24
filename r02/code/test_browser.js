const fs=require("fs"),assert=require("assert"),{R,audit}=require("./browser_core.js"),data=require("./cases.json");
const lines=fs.readFileSync("../results/pair_bounds.csv","utf8").trim().split(/\r?\n/).slice(1);
let key="",out,checks=0;
for(const line of lines){const [c,p,r,e,a,b,lower,upper]=line.split(",");const k=[c,p,r,e].join("|");if(k!==key){out=audit(data[c],R.parse(r),R.parse(e),Number(p));key=k}
const v=out.find(z=>z.name===a).pairs.find(z=>data[c].names[z.rival]===b);
assert.strictEqual(v.lower.str(),lower);assert.strictEqual(v.upper.str(),upper);checks+=2}
console.log(checks+" exact browser/Python endpoint comparisons passed.");
