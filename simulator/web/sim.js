// Memory layout and controls for engine.wasm. Used by worker.js and by the accuracy test in Node.
class Sim{
 // wiring: {n, start:Int32Array, post:Int32Array, w:Int16Array}
 static async create(module,wiring,seed){const n=wiring.n,edges=wiring.post.length,s=new Sim();s.n=n;let at=256;const put=b=>{const p=at;at=(at+b+63)&~63;return p};
  const P={start:put((n+1)*4),post:put(edges*4),w:put(edges*2),silent:put(n),rate:put(n*4),driven:put(n*4),slot:put(n*4),id:put(n*4),x:put(n*4),g:put(n*4),last:put(n*4),wait:put(n*4),queue:put(n*72),queue_n:put(72),fired:put(n*4),counts:put(n*4)};
  const memory=new WebAssembly.Memory({initial:Math.ceil(at/65536)+1});const env={};
  for(const i of WebAssembly.Module.imports(module))env[i.name]=i.kind==='memory'?memory:i.kind==='table'?new WebAssembly.Table({initial:0,element:'anyfunc'}):i.kind==='global'?new WebAssembly.Global({value:'i32',mutable:i.name==='__stack_pointer'},0):()=>{throw Error('unexpected import '+i.name)};
  const inst=await WebAssembly.instantiate(module,{env}),B=memory.buffer;s.run=inst.exports.sim_step;s.head=new Int32Array(B,64,22);
  s.start=new Int32Array(B,P.start,n+1);s.start.set(wiring.start);s.post=new Int32Array(B,P.post,edges);s.post.set(wiring.post);s.w=new Int16Array(B,P.w,edges);s.w.set(wiring.w);
  s.silent=new Int8Array(B,P.silent,n);s.rates=new Float32Array(B,P.rate,n);s.driven=new Int32Array(B,P.driven,n);s.slot=new Int32Array(B,P.slot,n);s.wait=new Int32Array(B,P.wait,n);s.queueN=new Int32Array(B,P.queue_n,18);s.counts=new Int32Array(B,P.counts,n);
  s.head.set([n,0,0,0,P.start,P.post,P.w,P.silent,P.rate,P.driven,P.slot,P.id,P.x,P.g,P.last,P.wait,P.queue,P.queue_n,P.fired,P.counts]);
  new BigUint64Array(B,64+80,1)[0]=BigInt(seed)*2654435769n+88172645463325252n;s.clear();return s}
 clear(){this.slot.fill(-1);this.queueN.fill(0);this.head[1]=this.head[2]=0}
 rate(i,hz){this.rates[i]=hz;if(this.slot[i]>=0)this.wait[this.slot[i]]=hz>0?0:22;let k=0;for(let j=0;j<this.n;j++)if(this.rates[j]>0)this.driven[k++]=j;this.head[3]=k}
 silence(i,on){this.silent[i]=on?1:0}
 step(steps){this.run(64,steps)}
}
// Unpack brain.bin: neuron IDs, link counts with the sign of each neuron, target gaps, synapse counts
function unpack(bytes,info){const n=info.n,E=info.edges,ids=new BigUint64Array(bytes.slice(0,n*8).buffer),deg=new Int32Array(bytes.slice(n*8,n*12).buffer),start=new Int32Array(n+1),post=new Int32Array(E),w=new Int16Array(E);let p=n*12;
 const next=()=>{let b=bytes[p++],v=b&127,s=7;while(b&128){b=bytes[p++];v|=(b&127)<<s;s+=7}return v};
 for(let i=0,e=0;i<n;i++){const d=Math.abs(deg[i]);for(let k=0,t=0;k<d;k++)post[e++]=t+=next();start[i+1]=e}
 for(let i=0,e=0;i<n;i++)for(const sign=deg[i]<0?-1:1;e<start[i+1];)w[e++]=sign*next();
 return{n,ids,start,post,w}}
if(typeof module!=='undefined')module.exports={Sim,unpack};
