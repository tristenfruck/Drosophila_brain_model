// Web version: answers the page's requests from a worker in this browser instead of a server.
(()=>{const waiting=new Map(),real=window.fetch.bind(window);let id=0,live;
 const box=document.createElement('div');box.style.cssText='position:fixed;inset:0;z-index:20;background:#10151aee;display:grid;place-content:center;gap:12px;text-align:center;padding:24px';
 box.innerHTML='<strong style="font-size:21px">Waking up the fly</strong><progress max="1" value="0" style="display:block;width:min(320px,80vw);margin:auto"></progress><span id="loadnote" role="status" style="color:#b9c7ce;max-width:44ch">Loading 127,400 neurons and 14.7 million connections (about 30 MB). It all runs in this browser tab.</span>';
 document.body.append(box);const note=t=>{box.querySelector('#loadnote').textContent=t},fail=t=>{box.querySelector('progress').remove();box.querySelector('strong').textContent='The fly could not start';note(t)};
 const foot=document.createElement('footer');foot.style.cssText='padding:0 20px 24px;color:#9badb6;font-size:13px;max-width:90ch';
 foot.innerHTML='The wiring and the firing follow a published model of the fly brain; the body is a cartoon. Model by Philip Shiu, Nico Spiller and colleagues (<a href="https://www.biorxiv.org/content/10.1101/2023.05.02.539144v1">paper</a>, <a href="https://github.com/philshiu/Drosophila_brain_model">original code</a>), built on <a href="https://flywire.ai/">FlyWire</a>. <a href="https://github.com/tristenfruck/Drosophila_brain_model">Code for this simulator</a>.';
 foot.querySelectorAll('a').forEach(a=>a.style.color='#ffc65c');document.body.append(foot);
 window.EventSource=class{constructor(){live=this}};
 if(!window.DecompressionStream||!window.WebAssembly)return fail('This browser is too old. Please try a current version of Chrome, Safari, Edge or Firefox.');
 const w=new Worker('worker.js');w.onerror=()=>fail('Something went wrong while loading. Try reloading, or use a computer if you are on a phone.');
 w.onmessage=({data:d})=>{if(d.frame)live?.onmessage({data:d.frame});else if('id'in d){waiting.get(d.id)(new Response(JSON.stringify(d.reply)));waiting.delete(d.id)}
  else if('progress'in d){box.querySelector('progress').value=d.progress;if(d.progress>=1)note('Connecting the neurons…')}else if(d.ready){box.remove();live?.onopen?.()}else if(d.failed)fail(d.failed+' Try reloading the page.')};
 window.fetch=(url,o={})=>/^\/(command|circuit|neuron)/.test(url)?new Promise(ok=>{waiting.set(++id,ok);w.postMessage({id,url,body:o.body})}):real(url,o);
 w.postMessage({load:1})})();
