// Guided experiments. Every expected result was measured in this model first (see README).
// `want` is the exact setup a step needs: it both checks the step and powers "Do it for me".
(()=>{
const N={gag:'600840',brake:'041430',busy:'695448',itch:'907434',gas:'272649'},I={gag:63437,brake:21319,busy:53886,itch:94426,gas:4346};
const LABS=[
{id:'sweet',title:'How sweet is sweet enough?',blurb:'Find the point where a taste becomes a decision.',read:'feed',steps:[
 {ask:'You are about to give a faint taste of sugar. What will the feeding neurons do?',options:['Nothing at all','Fire a little','Fire at full strength'],right:0,
  text:'Set Sugar to 30 Hz, a faint taste.',want:{rates:{sugar:30}},slider:'sugar',name:'Faint',after:'The sugar sensors are firing, but the message fades out before it reaches the mouth. It is like knocking too softly for anyone to answer.'},
 {text:'Now double it: set Sugar to 60 Hz.',want:{rates:{sugar:60}},slider:'sugar',name:'Medium',after:'Twice the sugar did not give twice the response. It went from almost nothing to a clear yes. That is a threshold, like a light switch rather than a dimmer.'},
 {ask:'Now more than double it again. What happens?',options:['It more than doubles too','It rises, but starts to level off','No change'],right:1,
  text:'Set Sugar to 150 Hz.',want:{rates:{sugar:150}},slider:'sugar',name:'Strong',after:'It rises, but it does not keep pace with the sugar. The circuit is getting close to its ceiling.'}],
 found:'The fly ignores faint sugar, decides quickly in the middle, and levels off at the top. Ignoring weak signals helps a brain avoid reacting to every stray whiff.'},
{id:'gag',title:'Undo the gag reflex',blurb:'One neuron out of 127,400 is holding the fly back.',read:'feed',steps:[
 {text:'Give the fly sugar.',want:{rates:{sugar:150}},item:'sugar',name:'Sugar',after:'A happy, hungry fly. This is your comparison point.'},
 {ask:'Bitter often means poison. What happens if you add it?',options:['It eats faster','It mostly stops eating','Nothing changes'],right:1,
  text:'Add bitter, and leave the sugar on.',want:{rates:{sugar:150,bitter:150}},item:'bitter',name:'+ Bitter',after:'The sugar is still there and its sensors are still firing, but bitter has slammed the brakes on.'},
 {ask:'Can switching off just one neuron bring its appetite back?',options:['No, the brain has backups','Yes, mostly'],right:1,
  text:'Switch off neuron …600840, and keep both tastes on.',want:{rates:{sugar:150,bitter:150},cut:['gag']},neuron:'gag',name:'One cut',after:'Most of its appetite is back, although it still tastes the bitter. You cut the brake cable.'}],
 found:'In this model, a single neuron carries most of the "stop, it is bitter" message to the feeding circuit. We found it by switching off 150 busy neurons one at a time.'},
{id:'itch',title:'Find the itch switch',blurb:'Make a clean fly scratch an itch that is not there.',read:'groom',steps:[
 {text:'Put dust on the antennae.',want:{rates:{touch:150}},item:'touch',name:'Dust',after:'About 146 touch sensors are reporting dust, and the fly starts cleaning.'},
 {ask:'One neuron, called aBN1, sits between the touch sensors and the cleaning command. If you switch it off, what happens?',options:['It cleans a bit less','It stops cleaning completely','It cleans more'],right:1,
  text:'Switch off aBN1, and keep the dust on.',want:{rates:{touch:150},cut:['itch']},neuron:'itch',name:'aBN1 off',after:'Still dusty, but no cleaning. All those sensors are shouting into a phone line you just unplugged.'},
 {ask:'Now the reverse. No dust at all, but you poke aBN1 yourself. What happens?',options:['Nothing, there is no dust','It cleans anyway'],right:1,
  text:'Take the dust away, switch aBN1 back on, then poke it.',want:{rates:{},poke:['itch']},neuron:'itch',item:'touch',name:'aBN1 poked',after:'A perfectly clean fly, scrubbing away. It has no way to know the itch is not real.'}],
 found:'In this model, cutting it stops the behaviour and poking it starts the behaviour. Scientists call that "necessary and sufficient". It is some of the best evidence you can get that a neuron controls something.'},
{id:'busy',title:'Busy is not the same as important',blurb:'Three suspects. Which one really matters?',read:'feed',steps:[
 {text:'Give the fly sugar, and look at the Busiest neurons list.',want:{rates:{sugar:150}},item:'sugar',name:'Normal',after:'Neuron …695448 tops the list. It is the hardest worker, after the sugar sensors themselves.'},
 {ask:'What happens to feeding if you switch off the busiest neuron?',options:['It collapses','It hardly changes','It goes up a lot'],right:1,
  text:'Switch off …695448.',want:{rates:{sugar:150},cut:['busy']},neuron:'busy',name:'Busiest off',after:'Any change is small, close to the natural wobble. It is working hard, but the feeding circuit barely relies on it.'},
 {text:'Switch …695448 back on, and switch off …041430 instead.',want:{rates:{sugar:150},cut:['brake']},undo:'busy',neuron:'brake',name:'…041430 off',after:'Feeding went up. This neuron was quietly holding the fly back, like a foot resting on the brake.'},
 {ask:'Last suspect: a neuron called "roundup". This time, take away the sugar and poke roundup. What will the fly do?',options:['Nothing, there is no food','Eat thin air'],right:1,
  text:'Take the sugar away, switch …041430 back on, then poke roundup.',want:{rates:{},poke:['gas']},undo:'brake',neuron:'gas',item:'sugar',name:'Roundup only',after:'It is trying to eat with no food in sight. One quiet neuron can start the whole behaviour.'}],
 found:'How often a neuron fires does not tell you how much it matters. The only way to know is to change it and watch, which is what the fuse test does for up to 100 neurons, one by one.'}];

const lab=$('lab'),done=new Set();try{JSON.parse(localStorage.getItem('fly-labs')||'[]').forEach(d=>done.add(d))}catch{}
let L=null,k=0,phase='',notes=[],guess=null,score=[0,0],from=0,total=0,frames=0,lastT=-1,hot=[];
const button=(t,f,cls='')=>el('button',{textContent:t,onclick:f,className:cls}),step=()=>L.steps[k];
const same=(list,keys=[])=>list.length===keys.length&&keys.every(q=>list.some(n=>n.i===I[q]));
const ready=w=>Object.keys(SENSES).every(s=>(last.state.rates[s]||0)===(w.rates[s]||0))&&same(last.state.silenced,w.cut)&&same(last.state.poked,w.poke);
function auto(){const w=step().want,s=last.state,flip=(now,keys=[],cmd)=>{const goal=keys.map(q=>I[q]);for(const i of new Set([...now.map(n=>n.i),...goal]))if(goal.includes(i)!==now.some(n=>n.i===i))send({[cmd]:i})};
 send({rates:Object.fromEntries(Object.keys(SENSES).map(q=>[q,w.rates[q]||0])),paused:false});flip(s.silenced,w.cut,'silence');flip(s.poked,w.poke,'poke')}
function light(){hot.forEach(e=>e.classList.remove('hot'));hot=[];if(phase!=='act')return;const s=step(),now=last.state,w=s.want;
 if(s.slider){const d=document.querySelector('details');d.open=true;hot.push($('s-'+s.slider).parentElement)}
 else if(s.item&&(now.rates[s.item]||0)!==(w.rates[s.item]||0))hot.push($('t-'+s.item));hot.forEach(e=>e.classList.add('hot'))}
function start(l){L=l;k=0;notes=[];score=[0,0];send({reset:true,speed:1,paused:false});pick(null);enter();lab.scrollIntoView({block:'nearest',behavior:calm?'auto':'smooth'})}
function enter(){guess=null;phase=step().ask?'ask':'act';show()}
function stop(){L=null;phase='';light();show()}
function next(){if(k+1<L.steps.length){k++;enter()}else{phase='end';done.add(L.id);try{localStorage.setItem('fly-labs',JSON.stringify([...done]))}catch{}show()}}
function chart(){const top=Math.max(40,...notes.map(n=>n.v)),what=L.read==='feed'?'Feeding':'Grooming';return el('div',{className:'notes'},el('h3',{textContent:'Your results: '+what.toLowerCase()+' neurons, spikes per second'}),
 ...L.steps.map((s,i)=>{const n=notes[i],b=el('b');b.style.width=n?Math.max(1,n.v/top*100)+'%':'0';b.style.background=L.read==='feed'?'var(--feed)':'var(--groom)';return el('div',{className:'note'},el('span',{textContent:s.name}),el('span',{className:'r'},b),el('span',{className:'num',textContent:n?Math.round(n.v):'–'}))}))}
function show(){light();
 if(!L){lab.replaceChildren(el('h2',{textContent:'Guided experiments'}),el('p',{textContent:'Each takes a minute or two. Make a prediction, change the brain, and see if you were right. Starting one resets the fly.'}),
  el('div',{className:'cards'},...LABS.map(l=>{const b=button('',()=>start(l),'card');b.append(el('strong',{textContent:l.title}),el('span',{textContent:l.blurb}),el('em',{textContent:done.has(l.id)?'✓ Done. Run it again':'Start'}));return b})));return}
 const s=step(),main=el('div',{className:'task'}),acts=el('div',{className:'acts'});
 if(phase==='ask'){main.append(el('p',{className:'big',textContent:s.ask}));s.options.forEach((o,i)=>acts.append(button(o,()=>{guess=i;phase='act';show()})))}
 else if(phase==='act'){main.append(el('p',{className:'big',textContent:s.text}));if(s.undo)acts.append(button('Show me …'+N[s.undo],()=>pick(I[s.undo])));if(s.neuron)acts.append(button('Show me '+(s.neuron==='itch'?'aBN1':s.neuron==='gas'?'roundup':'…'+N[s.neuron]),()=>pick(I[s.neuron])));acts.append(button('Do it for me',auto))}
 else if(phase==='measure')main.append(el('p',{className:'big',textContent:'Measuring…'}),el('progress',{id:'labprog',max:1,value:0}));
 else if(phase==='after'){const v=notes[k].v,p=notes[k-1]?.v;main.append(el('p',{className:'big',textContent:`${L.read==='feed'?'Feeding':'Grooming'}: ${p===undefined?'':Math.round(p)+' → '}${Math.round(v)} spikes per second.`}));
  if(guess!==null)main.append(el('p',{className:guess===s.right?'pos':'',textContent:guess===s.right?'You called it.':`You guessed "${s.options[guess]}". Surprises are the useful part.`}));main.append(el('p',{textContent:s.after}));acts.append(button(k+1<L.steps.length?'Next step':'What did I find?',next,'go'))}
 else{main.append(el('p',{className:'big',textContent:'What you found'}),el('p',{textContent:L.found}),el('p',{textContent:`${score[1]?`You predicted ${score[0]} of ${score[1]} correctly. `:''}The fly is yours now, so try your own version.`}));const n=LABS.find(l=>!done.has(l.id));if(n)acts.append(button('Next: '+n.title,()=>start(n),'go'));acts.append(button('All experiments',stop))}
 main.append(acts);lab.replaceChildren(el('div',{className:'head'},el('h2',{textContent:L.title}),el('span',{className:'num dim',textContent:phase==='end'?'Finished':`Step ${k+1} of ${L.steps.length}`}),...(phase==='end'?[]:[button('Leave',stop)])),el('div',{className:'run'},main,chart()))}
// Watch the live brain: notice when a step is set up, let it settle for 1 s of fly time, then average 2 s
setInterval(()=>{if(!L||(phase!=='act'&&phase!=='measure'))return;light();const ok=ready(step().want);
 if(phase==='act'){if(ok){phase='measure';from=last.t;total=frames=0;lastT=-1;show()}return}
 if(!ok||last.t<from){phase='act';return show()}
 if(last.t!==lastT){lastT=last.t;if(last.t>from+1000){total+=last[L.read];frames++}}
 const p=$('labprog');if(p)p.value=Math.min(1,(last.t-from)/3000);
 if(last.t>from+3000&&frames){notes[k]={v:total/frames};if(guess!==null){score[1]++;if(guess===step().right)score[0]++}phase='after';show()}},60);
show();window.flyLabs={LABS,start,auto,next,phase:()=>phase,notes:()=>notes,choose:i=>{guess=i;phase='act';show()},stop};
})();
