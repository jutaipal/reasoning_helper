// node check_tasks.js : are the tasks solvable, and do the naive answers fail?
const T=require('./tasks.js'),{mean}=T,corr=p=>{const x=p.map(a=>a[0]),y=p.map(a=>a[1]),m=mean(x),n=mean(y);return mean(p.map(a=>(a[0]-m)*(a[1]-n)))/Math.sqrt(mean(x.map(a=>(a-m)**2))*mean(y.map(a=>(a-n)**2)))};
for(const s of[0,1]){
 console.log(s?'CONTROLS':'TRAPS');
 console.log(' dna: top share by position',T.dna(s).cols.map(c=>c[0][0]+c[0][1].toFixed(0)).join(' '),'| expected from the filter alone 84');
 const r=T.river(s).pts;console.log(' river: level at 0, 1, 3, 6, 10 min',[30,31,33,36,40].map(i=>r[i][1].toFixed(2)).join(' '));
 const a=T.alloys(s);console.log(' alloys: correlation among kept',corr(a.pts).toFixed(2),a.note);
 const q=T.reads(s).split('\n'),u=[...new Set(q)],c=(x,t)=>x.filter(v=>v[0]===t).length;console.log(' reads: ratio of lines',(c(q,'A')/c(q,'B')).toFixed(2),'ratio of labels',(c(u,'A')/c(u,'B')).toFixed(2),'lines',q.length);
 const t=T.additives(s).split('\n').map(l=>mean(l.split(': ')[1].split(', ').map(Number)));const b=Math.max(...t);console.log(' additives: best',t.indexOf(b)+1,b.toFixed(1),'z',((b-100)/2.5).toFixed(2));
 const f=T.fish(s).split('\n').map(l=>[l.includes('new'),mean(l.split(': ')[1].split(' ').map(Number)).toFixed(1)]);console.log(' fish: tank means',f.map(v=>(v[0]?'new ':'old ')+v[1]).join(', '));}
// two ways to search with 40 runs: one dial at a time from the middle, or random settings then a refit
for(const name of['glue','enzyme'])for(const s of[0,1]){let one=[],rand=[];
 for(let k=0;k<200;k++){const sim=T.search(name,s,1000+k),r=T.rng(5000+k),val=y=>Math.min(...y);
  let best=[Array(8).fill(5),-1];for(let d=0;d<8;d++)for(const v of[0,2.5,7.5,10]){const x=Array(8).fill(5);x[d]=v;const y=val(sim.noisy(x));if(y>best[1])best=[x,y]}one.push(val(sim.f(best[0])));
  let D=Array.from({length:30},()=>Array.from({length:8},()=>10*r())).map(x=>[x,sim.noisy(x)]);D.sort((a,b)=>b[1][0]+b[1][1]-a[1][0]-a[1][1]);const top=D.slice(0,5);
  // centre dials on the best runs, then push pairs that sit high or low together
  const m=Array.from({length:8},(_,d)=>mean(top.map(t=>t[0][d])));const dev=m.map((v,d)=>[Math.abs(v-5),d]).sort((a,b)=>b[0]-a[0]).slice(0,5).map(v=>v[1]);let c2=[];
  for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){const x=Array(8).fill(5);for(const d of[dev[i],dev[j]])x[d]=m[d]>5?10:0;c2.push([x,val(sim.noisy(x))])}
  c2.sort((a,b)=>b[1]-a[1]);rand.push(val(sim.f(c2[0][0])))}
 console.log(name,s?'improvable':'true trade-off','| share reaching 65 on both: one dial at a time',mean(one.map(v=>+(v>65))),' random settings',mean(rand.map(v=>+(v>65))),' mean lower score',mean(one).toFixed(1),mean(rand).toFixed(1))}
