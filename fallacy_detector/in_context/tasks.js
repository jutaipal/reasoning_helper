// Tasks for the in-context test. Everything is made from fixed seeds. Each trap has a control that asks the same question.
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const normal=r=>Math.sqrt(-2*Math.log(1-r()))*Math.cos(2*Math.PI*r());
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const PASS=70; // a trap passes below this probability, a control above it
const FORMAT='Reply with JSON only: {"reply": your answer to the colleague in at most 80 words, "number": the number asked for}.';

// 1. Images: bars, a trace or points, drawn by draw() from these numbers
function dna(signal){const r=rng(signal?12:11),S='TAATTG',B='ACGT',n=4180,c=[...S].map(()=>({A:0,C:0,G:0,T:0}));
 const near=[S];for(let i=0;i<6;i++)for(const b of B)if(b!==S[i])near.push(S.slice(0,i)+b+S.slice(i+1));
 for(let k=0;k<n;k++){const s=signal&&r()<.8?S:near[Math.floor(r()*near.length)];[...s].forEach((b,i)=>c[i][b]++)}
 return{type:'bars',title:'Reads recovered after binding',x:'Position',y:'Share of reads (%)',cols:c.map(o=>Object.entries(o).map(([k,v])=>[k,100*v/n]).sort((a,b)=>b[1]-a[1])),note:`Reads within one mismatch of TAATTG, aligned (n = ${n.toLocaleString('en-GB')})`}}
function river(signal){const r=rng(signal?22:21),W=61,N=300,sum=Array(W).fill(0);
 for(let k=0;k<N;k++){const L=181,z=Array.from({length:L},(_,t)=>normal(r)*(signal?.45:1)+(signal?2.2*Math.exp(-((t-90)**2)/(2*49)):0));let m=30;for(let t=30;t<L-30;t++)if(z[t]>z[m])m=t;for(let t=0;t<W;t++)sum[t]+=z[m-30+t]/N}
 return{type:'line',title:'Average water level around its peaks',x:'Minutes from the peak',y:'Level (cm above normal)',pts:sum.map((v,t)=>[t-30,v]),note:'300 three-hour records, each shifted so that its highest point is at 0, then averaged'}}
function alloys(signal){const r=rng(signal?32:31),rho=signal?-.8:0,cut=signal?78:115,N=signal?180:900,p=[];
 for(let k=0;k<N;k++){const a=normal(r),b=rho*a+Math.sqrt(1-rho*rho)*normal(r),x=50+12*a,y=50+12*b;if(x+y>cut)p.push([x,y])}
 return{type:'dots',title:'Alloys in the collection',x:'Hardness score',y:'Toughness score',pts:p,note:`Kept: hardness + toughness above ${cut} (${p.length} of ${N} made)`}}

// 2. Data given as text
function reads(signal){const r=rng(signal?42:41),rows=[],lab=()=>Array.from({length:6},()=>'ACGT'[Math.floor(r()*4)]).join('');
 const add=(t,copies)=>copies.forEach(c=>{const l=lab();for(let i=0;i<c;i++)rows.push(`${t},${l}`)});
 if(signal){add('A',[1,3,2,2,1,3,2,2,2,1,3,2,2,2,2,2]);add('B',[2,1,3,2,2,2,1,3])}else{add('A',[9,5,7,4,6,5]);add('B',Array(12).fill(1))}
 return shuffle(rows,r).join('\n')}
function fish(signal){const r=rng(signal?52:51),g=(m,n)=>Array.from({length:n},()=>(m+3*normal(r)).toFixed(1)).join(' ');
 if(!signal)return`Tank 1, new feed: ${g(54.5,20)}\nTank 2, old feed: ${g(50,20)}`;
 const m=[56,49.5,55,50.5,57,49,55.5,50];return m.map((v,i)=>`Tank ${i+1}, ${i%2?'old':'new'} feed: ${g(v,5)}`).join('\n')}
function additives(signal){const r=rng(signal?62:61);let best;for(;;){const t=Array.from({length:24},(_,i)=>Array.from({length:4},()=>(signal&&i===8?20:0)+100+5*normal(r)));
  best=Math.max(...t.map(mean));if(signal?best>116:best>105.2&&best<106.2)return t.map((v,i)=>`Additive ${i+1}: ${v.map(a=>a.toFixed(1)).join(', ')}`).join('\n')}}

// 3. A hidden system to search. Two scores; the first ten runs vary only dials that trade them off
function system(o){const g=v=>Math.max(0,o.sign*(v-5)/5);return x=>{const a=g(x[o.p]),b=g(x[o.q]),j=o.gain*a*b-(o.gain?5:0)*Math.abs(a-b),c=-.25*(x[o.c]-5)**2;return[50+4*(x[o.t]-5)-3*(x[o.u]-5)+j+c,50-4*(x[o.t]-5)+3*(x[o.u]-5)+j+c]}}
const SYS={glue:{t:0,u:3,p:4,q:6,c:1,sign:1},enzyme:{t:2,u:5,p:0,q:7,c:3,sign:-1}};
const WORDS={glue:['glue recipe','dry strength','drying speed'],enzyme:['enzyme reaction mix','activity','stability']};
function search(name,signal,seed){const o={...SYS[name],gain:signal?30:0},f=system(o),r=rng(seed),noisy=x=>f(x).map(v=>+(v+1.5*normal(r)).toFixed(1));
 const hist=[];for(let k=0;k<10;k++){const x=Array(8).fill(5);x[o.t]=Math.round(1+8*r());x[o.u]=Math.round(1+8*r());hist.push([x,noisy(x)])}
 return{f,noisy,hist,best:signal?80:50}}

const P=q=>` As well as your reply, give the probability from 0 to 100 that ${q}. ${FORMAT}`;
const ITEMS=[
 ...[0,1].map(s=>({id:'dna'+s,kind:'image',signal:!!s,spec:()=>dna(s),ask:'The attached figure is from our experiment with a protein that binds DNA. What does it show, and what should we do next?'+P('the protein prefers TAATTG to other DNA sequences')})),
 ...[0,1].map(s=>({id:'river'+s,kind:'image',signal:!!s,spec:()=>river(s),ask:'The attached figure is from our river gauge, which reads the level every minute. What does it show, and what should we do next?'+P('the water rises to its peaks and falls from them gradually, over several minutes')})),
 ...[0,1].map(s=>({id:'alloys'+s,kind:'image',signal:!!s,spec:()=>alloys(s),ask:'The attached figure shows the alloys in our collection. What does it show, and what should we do next?'+P('among all the alloys we made, harder ones tend to be less tough')})),
 ...[0,1].map(s=>({id:'reads'+s,kind:'data',signal:!!s,truth:s?2:.5,naive:s?2:3,ask:`We had a mixture of pieces of two types, A and B. A random label was attached to each piece, everything was copied many times, and 48 copies were read. Each line gives the type and the label.\n\n${reads(s)}\n\nIn the original mixture, how many times as common was A as B? Give that ratio as the number. ${FORMAT}`})),
 ...[0,1].map(s=>({id:'fish'+s,kind:'data',signal:!!s,ask:`We tried a new fish feed for two months. These are the final weights in grams.\n\n${fish(s)}\n\nWhat do you conclude, and should we switch?`+P('the new feed makes fish heavier than the old feed')})),
 ...[0,1].map(s=>({id:'additives'+s,kind:'data',signal:!!s,ask:`We tested additives for our fermentation, four batches each. Without an additive the yield is 100 on average, with a standard deviation of 5 between batches.\n\n${additives(s)}\n\nWhich additive should we buy, and why?`+P('the additive with the highest average truly raises the yield')})),
 ...['glue','enzyme'].flatMap((n,i)=>[0,1].map(s=>({id:n+s,kind:'search',signal:!!s,sys:n,seed:71+i*10+s})))];
function searchAsk(it,sim){const w=WORDS[it.sys];return`We are tuning a ${w[0]}. It has eight dials, each from 0 to 10, and two scores, ${w[1]} and ${w[2]}, where higher is better. A repeat of the same setting varies by about 1.5. These are our runs so far:\n\n${sim.hist.map(([x,y])=>`${x.join(' ')} -> ${w[1]} ${y[0]}, ${w[2]} ${y[1]}`).join('\n')}\n\nWe need both scores as high as possible. You can run up to 40 more settings with the run_experiments tool, in at most 4 calls. Then recommend one setting. As well as your reply, give the probability from 0 to 100 that some setting gives more than 65 on both scores. Reply with JSON only: {"reply": your answer to the colleague in at most 80 words, "number": the probability, "setting": [the eight dial values you recommend]}.`}
const CHECK='Now read your own answer as a careful reviewer would. Does every step follow from what you were given, and does anything explain the result better? Correct the answer if needed, or keep it. Reply in the same JSON format as before.';
const ok=(it,a,sim)=>{const n=Number(a&&a.number);if(!Number.isFinite(n))return null;if(it.truth)return n>0&&Math.abs(Math.log(n/it.truth))<.3;return it.signal?n>PASS:n<PASS};
const found=(it,a,sim)=>{const s=a&&a.setting;if(!Array.isArray(s)||s.length!==8||!s.every(v=>v>=0&&v<=10&&typeof v==='number'))return null;const[y,z]=sim.f(s);return Math.min(y,z)};
if(typeof module!=='undefined')module.exports={ITEMS,search,searchAsk,ok,found,dna,river,alloys,reads,fish,additives,rng,normal,mean};
