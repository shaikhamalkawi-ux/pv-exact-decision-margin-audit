const fs=require('fs'), vm=require('vm'), assert=require('assert'),TV=require('./tv_browser.js');
const root=__dirname+'/../results/';
const html=fs.readFileSync(__dirname+'/tv.html','utf8');
const ids={};function node(){return {textContent:'',value:'',className:'',files:[],children:[],addEventListener(){},replaceChildren(){this.children=[]},append(x){this.children.push(x)}}}
const document={getElementById(id){return ids[id]??(ids[id]=node())},createElement(){return node()}};
for(const [k,v] of Object.entries({radius:'20',eps:'0',year:'2021',level:'coarse',p1:'80'}))document.getElementById(k).value=v;
const context={document,TV,console};vm.createContext(context);
const script=html.split('<script>').pop().split('</script>')[0];vm.runInContext(script,context);
(async()=>{
assert(ids.pr.textContent.startsWith('7/30'));assert(ids.jr.textContent.startsWith('7/15'));
const raw=fs.readFileSync(root+'r05_local_resolution_import.csv','utf8');ids.file.files=[{text:async()=>raw}];await ids.file.onchange();const e=JSON.parse(fs.readFileSync(root+'r05_extended_summary.json','utf8'))['2021'];
assert(Math.abs(Number(ids.nom.textContent)-e.nominal)<5.1e-7);assert(Math.abs(parseFloat(ids.threshold.textContent)/100-e.coarse.first_loss)<5.1e-6);
ids.level.value='fine';await ids.level.onchange();assert(Math.abs(parseFloat(ids.threshold.textContent)/100-e.fine.first_loss)<5.1e-6);
ids.rows.value='A,1,1/2\nB,-1,1/2';ids.radius.value='0';vm.runInContext('render()',context);assert(ids.status.textContent.includes('ABSTAIN'));assert(ids.threshold.textContent==='0.000%');
ids.rows.value='bad,1,1/3';vm.runInContext('render()',context);assert(ids.status.textContent.includes('Invalid'));
console.log('PASS real 2021 coarse+fine CSV import, nominal/threshold parity; synthetic tie, invalid masses, exact strict joint demo. Browser DOM logic simulated in Node; live deployment check is separate.');
})().catch(e=>{console.error(e);process.exit(1)});
