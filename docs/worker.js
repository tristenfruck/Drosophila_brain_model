// Does in the visitor's browser what server.py does on a computer.
importScripts('sim.js');
const FRAME=50,MEMORY=250,POKE=150;let wiring,engine,info,sim,smooth,sensory,FEED,GROOM,clock=0,test={},state;
const sum=a=>a.reduce((p,q)=>p+q,0),round1=v=>Math.round(v*10)/10,mean=(a,I)=>sum(I.map(i=>a[i]))/I.length,fresh=()=>Object.fromEntries(Object.keys(info.senses).map(k=>[k,0]));
const describe=i=>{const id=String(wiring.ids[i]);return{i,id,name:info.names[id]||'',sense:sensory.has(i)}};
const ranked=(min,max=1e9)=>{const a=[];for(let i=0;i<smooth.length;i++)if(smooth[i]>min)a.push(i);return a.sort((p,q)=>smooth[q]-smooth[p]).slice(0,max)};

// --- helper role: copies of the brain that run the fuse test
let helper;async function help(d){if(d.wiring){helper=await Sim.create(d.engine,d.wiring,d.seed);return postMessage({ready:1})}
 const s=helper;s.rates.fill(0);s.silent.fill(0);s.clear();for(const[i,hz]of d.rates)s.rate(i,hz);for(const i of d.off)s.silence(i,1);const res=[];
 for(let k=0;k<d.tries;k++){s.clear();s.counts.fill(0);s.step(10000);res.push(mean(s.counts,d.read))}postMessage({cut:d.cut,res})}

async function load(){
 info=await(await fetch('brain.json')).json();const bin=await fetch('brain.bin.gz');if(!bin.ok)throw Error('The brain file could not be loaded.');let got=0;
 const counted=bin.body.pipeThrough(new TransformStream({transform(c,q){got+=c.length;postMessage({progress:Math.min(1,got/info.packed)});q.enqueue(c)}})).pipeThrough(new DecompressionStream('gzip'));
 const bytes=new Uint8Array(await new Response(counted).arrayBuffer());engine=await WebAssembly.compile(await(await fetch('engine.wasm')).arrayBuffer());
 wiring=unpack(bytes,info);sim=await Sim.create(engine,wiring,Date.now()%2**31);wiring={...wiring,start:sim.start,post:sim.post,w:sim.w};
 smooth=new Float64Array(info.n);sensory=new Set(Object.values(info.senses).flat());FEED=info.feed;GROOM=info.groom;state={rates:fresh(),silenced:[],poked:[],speed:.25,paused:false};postMessage({ready:1});loop()}

function loop(){const t0=performance.now();let ms=0;sim.counts.fill(0);
 if(!state.paused){const target=FRAME*state.speed;while(ms<target-1e-6&&performance.now()-t0<FRAME*.8){const p=Math.min(2.5,target-ms);sim.step(Math.max(1,Math.round(p*10)));ms+=p}
  const keep=Math.exp(-ms/MEMORY),add=1000/ms*(1-keep);for(let i=0;i<smooth.length;i++)smooth[i]=smooth[i]*keep+sim.counts[i]*add;clock+=ms}
 const hit=[];let spikes=0,active=0;for(let i=0;i<smooth.length;i++){const c=sim.counts[i];if(c){hit.push(i);spikes+=c}if(smooth[i]>1)active++}
 const all=ranked(.5,400),top=[...all.filter(i=>!sensory.has(i)).slice(0,40),...all.filter(i=>sensory.has(i)).slice(0,40)].sort((a,b)=>smooth[b]-smooth[a]).map(i=>({...describe(i),hz:round1(smooth[i])}));
 const u=new Uint8Array(new Uint32Array(hit).buffer);let raw='';for(let i=0;i<u.length;i+=8192)raw+=String.fromCharCode(...u.subarray(i,i+8192));
 postMessage({frame:JSON.stringify({t:round1(clock),ms:round1(ms),spikes,active,feed:round1(mean(smooth,FEED)),groom:round1(mean(smooth,GROOM)),top,hit:btoa(raw),state:{...state,silenced:state.silenced.map(describe),poked:state.poked.map(describe)},test})});
 setTimeout(loop,Math.max(2,FRAME-(performance.now()-t0)))}

function command(m){const flip=(list,i)=>{const k=list.indexOf(i);k<0?list.push(i):list.splice(k,1);return k<0};
 for(const[k,hz]of Object.entries(m.rates||{})){for(const i of info.senses[k])sim.rate(i,hz);state.rates[k]=hz}
 if('speed'in m)state.speed=Math.max(.02,Math.min(1,m.speed));if('paused'in m)state.paused=!!m.paused;
 if('silence'in m)sim.silence(m.silence,flip(state.silenced,m.silence));if('poke'in m&&!sensory.has(m.poke))sim.rate(m.poke,flip(state.poked,m.poke)?POKE:0);
 if(m.reset){sim.rates.fill(0);sim.silent.fill(0);sim.rate(0,0);Object.assign(state,{rates:fresh(),silenced:[],poked:[],paused:false});sim.clear();smooth.fill(0);clock=0}
 if(m.test&&!test.running)fuse();return{}}

const links=i=>{const a=[];for(let j=wiring.start[i];j<wiring.start[i+1];j++)a.push([wiring.post[j],wiring.w[j]]);return a};
function inputs(i){const a=[];for(let j=0,s=0;j<wiring.post.length;j++)if(wiring.post[j]===i){while(wiring.start[s+1]<=j)s++;a.push([s,wiring.w[j]])}return a}
function inspect(i){const best=a=>[...a].sort((p,q)=>Math.abs(q[1])-Math.abs(p[1])).slice(0,6).map(([k,syn])=>({...describe(k),syn,hz:round1(smooth[k])})),a=inputs(i),b=links(i);
 return{...describe(i),hz:round1(smooth[i]),n_in:a.length,n_out:b.length,inputs:best(a),outputs:best(b),silenced:state.silenced.includes(i),poked:state.poked.includes(i)}}

function circuit(size=44,most=150){const on=Object.keys(state.rates).filter(k=>state.rates[k]>0),extra=[...state.poked,...state.silenced],out=[...FEED,...GROOM].filter(i=>smooth[i]>1),busy=ranked(3,600).filter(i=>!sensory.has(i)&&!out.includes(i)).slice(0,size);
 for(const i of extra)if(!busy.includes(i)&&!out.includes(i))busy.push(i);const real=[...busy,...out],inside=new Set(real),edges=[];
 const gather=(src,cells)=>{const tot=new Map();for(const c of cells)for(const[p,w]of links(c))if(inside.has(p))tot.set(p,(tot.get(p)||0)+w);for(const[p,w]of tot)if(Math.abs(w)>=5&&p!==src)edges.push([src,p,w])};
 for(const k of on)gather('s:'+k,info.senses[k]);for(const i of real)gather(i,[i]);
 const hop=new Map();let wave=[...on.map(k=>'s:'+k),...state.poked.filter(i=>inside.has(i))],depth=0;for(const i of wave)hop.set(i,0);
 while(wave.length){depth++;const now=new Set(wave);wave=[...new Set(edges.filter(([a,b,w])=>w>0&&now.has(a)&&!hop.has(b)).map(e=>e[1]))];for(const i of wave)hop.set(i,depth)}
 const col=new Map(real.map(i=>[i,out.includes(i)?4:Math.min(3,Math.max(hop.get(i)??3,extra.includes(i)?0:1))]));for(const k of on)col.set('s:'+k,0);
 edges.sort((a,b)=>Math.abs(b[2])-Math.abs(a[2]));const kept=[...edges.slice(0,most),...edges.slice(most).filter(e=>out.includes(e[1])).slice(0,20)];
 const y=new Map(),cols=[0,1,2,3,4].map(c=>[...col.keys()].filter(i=>col.get(i)===c)),place=c=>c.forEach((i,r)=>y.set(i,(r+.5)/c.length));cols.forEach(place);
 for(let k=0;k<6;k++)for(const c of cols){const pull=new Map(c.map(i=>{const v=kept.filter(e=>e[0]===i||e[1]===i).map(e=>y.get(e[0]===i?e[1]:e[0]));return[i,v.length?sum(v)/v.length:y.get(i)]}));place([...c].sort((a,b)=>pull.get(a)-pull.get(b)))}
 return{edges:kept,nodes:[...col.keys()].map(i=>typeof i==='string'?{i,name:i.slice(2),x:0,y:y.get(i),hz:state.rates[i.slice(2)],group:i.slice(2)}:{...describe(i),x:col.get(i),y:y.get(i),hz:round1(smooth[i]),out:out.includes(i)})}}

const sd=a=>{const m=sum(a)/a.length;return Math.sqrt(sum(a.map(v=>(v-m)**2))/(a.length-1))};
async function fuse(tries=6,baseJobs=4,most=100){test={running:true,done:0,total:1};const crew=[];
 try{const feeding=mean(smooth,FEED)>=mean(smooth,GROOM),read=feeding?FEED:GROOM,off=[...state.silenced];if(mean(smooth,read)<5){test={error:'Give the fly sugar or dust first, so there is a behaviour to test.'};return}
  const rates=[...Object.entries(state.rates).filter(e=>e[1]).flatMap(([k,hz])=>info.senses[k].map(i=>[i,hz])),...state.poked.map(i=>[i,POKE])];
  const picks=ranked(5).filter(i=>!sensory.has(i)&&!read.includes(i)&&!off.includes(i)).slice(0,most),jobs=[...Array(baseJobs).fill(null),...picks],got=[];Object.assign(test,{total:jobs.length,what:feeding?'feeding':'grooming'});
  const size=Math.max(1,Math.min(3,Math.floor((navigator.hardwareConcurrency||2)/2)));let next=0;
  await Promise.all([...Array(size)].map((_,c)=>new Promise((ok,bad)=>{const h=new Worker('worker.js');crew.push(h);h.onerror=e=>bad(Error(e.message||'not enough memory'));
   h.onmessage=({data})=>{if(data.res){got.push(data);test.done++}if(next>=jobs.length)return ok();const cut=jobs[next++];h.postMessage({help:1,cut,tries,rates,read,off:cut===null?off:[...off,cut]})};
   h.postMessage({help:1,engine,wiring:{n:wiring.n,start:wiring.start.slice(),post:wiring.post.slice(),w:wiring.w.slice()},seed:1000+c})})));
  const base=got.filter(g=>g.cut===null).flatMap(g=>g.res),b=sum(base)/base.length,rows=[];
  for(const{cut,res}of got){if(cut===null)continue;const change=sum(res)/tries-b,noise=Math.max(sd(base),sd(res))*Math.sqrt(1/tries+1/base.length);if(Math.abs(change)>3.5*noise&&Math.abs(change)>1)rows.push({...describe(cut),change:round1(change)})}
  rows.sort((p,q)=>Math.abs(q.change)-Math.abs(p.change));Object.assign(test,{base:round1(b),tested:picks.length,mattered:rows.length,rows:rows.slice(0,12)})
 }catch(e){test={error:'The test failed: '+e.message}}finally{test.running=false;crew.forEach(h=>h.terminate())}}

onmessage=({data:d})=>{if(d.help)return help(d);if(d.load)return load().catch(e=>postMessage({failed:e.message}));
 const q=new URL(d.url,'http://x');postMessage({id:d.id,reply:q.pathname==='/command'?command(JSON.parse(d.body)):q.pathname==='/circuit'?circuit():inspect(+q.searchParams.get('i'))})};
