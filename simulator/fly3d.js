// The fly in 3D, drawn with plain WebGL 2. It only draws: the pose is passed in by the page.
// Units: the body is about 3 long, the ground is y = 0, the head points to -x.
function FlyScene(canvas){
 const gl=canvas.getContext('webgl2',{antialias:true,stencil:true,alpha:true});if(!gl)return null;
 const VS=`#version 300 es
 in vec3 p;in vec3 n;uniform mat4 V,M;uniform mat3 Q;uniform float taper;out vec3 L,N,W;
 void main(){vec3 q=p;q.xz*=mix(1.,taper,taper<0.?0.:p.y);L=p;vec4 w=M*vec4(q,1.);W=w.xyz;N=Q*n;gl_Position=V*w;}`;
 const FS=`#version 300 es
 precision highp float;in vec3 L,N,W;out vec4 o;uniform vec3 eye,col;uniform float alpha,glow,time;uniform int kind;uniform sampler2D tex;
 float hash(vec3 p){return fract(sin(dot(floor(p),vec3(127.1,311.7,74.7)))*43758.5);}
 void main(){
  if(kind==7){o=vec4(0,0,0,alpha);return;}
  if(kind==6){float r=length(L.xz);float a=smoothstep(1.,.25,r);o=vec4(vec3(.125,.17,.2)*a,a);return;}
  if(kind==8){float r=length(L.xy);float a=pow(max(0.,1.-r),2.2)*alpha;o=vec4(vec3(1.,.55,.18)*a,0.);return;}
  vec3 n=normalize(N),v=normalize(eye-W),c=col*col;if(dot(n,v)<0.)n=-n;
  float shine=24.,spec=.18,a=alpha;vec3 emit=vec3(0);
  if(kind==4){vec4 t=texture(tex,vec2(L.x,L.z*.5+.5));float f=1.-abs(dot(n,v));vec3 film=.5+.5*cos(6.28*(vec3(.0,.33,.67)+f*1.3+L.x*.5));
   vec3 k=mix(vec3(.62,.78,.86),film,.15)*(.75+.35*abs(n.y));k=mix(k,vec3(.2,.26,.3),t.g);float s=pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.45,.85,.55)))),18.);float al=t.a*alpha*(.3+.45*t.g+.3*f+s*.5);o=vec4((k+s*.6)*al,al);return;}
  if(kind==1){float x=L.y,band=smoothstep(.55,.8,fract(x*6.2+.12))*smoothstep(.08,.16,x);float tip=smoothstep(.74,.8,x);float belly=smoothstep(.15,-.6,L.x);c=mix(c,c*.16,max(band*(1.-belly*.85),tip));c=mix(c,vec3(.62,.42,.2),belly*.5*(1.-tip));spec=.3;}
  if(kind==10){float z=abs(L.z),up=smoothstep(.25,.7,L.y);c*=1.-.5*up*(smoothstep(.09,.03,abs(z-.16))+smoothstep(.08,.03,abs(z-.42))*smoothstep(-.7,-.2,L.x));c=mix(c,vec3(.42,.27,.13),smoothstep(.1,-.8,L.y)*.5);}
  if(kind!=2&&kind!=5)c*=.88+.24*hash(L*46.);
  if(kind==2){vec2 g=vec2(atan(L.y,L.x)*0.,0.);g=vec2(L.x*15.,L.y*17.);g.x+=.5*mod(floor(g.y),2.);vec2 f=fract(g)-.5;float d=smoothstep(.5,.2,length(f));c*=.45+.75*d;spec=.75;shine=40.;c+=vec3(.25,.02,.01)*pow(1.-max(0.,dot(n,v)),2.);}
  if(kind==3){vec3 q=L-vec3(.35,.72,.28*sign(L.z));float b=exp(-dot(q*vec3(1.5,1.7,3.),q*vec3(1.5,1.7,3.))*2.6);c=mix(c,vec3(.03,.012,.006),b*.75);emit=vec3(1.,.42,.09)*b*glow*2.6+vec3(1.,.75,.35)*pow(b,3.)*glow*2.;}
  if(kind==5){spec=1.2;shine=70.;float f=pow(1.-max(0.,dot(n,v)),2.);c=c*1.1+f*.25;a=.82+.18*f;}
  if(kind==9){o=vec4(sqrt(c),1.)*alpha;return;}
  vec3 key=normalize(vec3(-.45,.85,.55)),h=normalize(key+v);float d=max(0.,dot(n,key)),wrap=max(0.,(dot(n,key)+.35)/1.35);
  vec3 light=vec3(1.6,1.48,1.3)*mix(d,wrap,.45)+mix(vec3(.1,.085,.075),vec3(.3,.38,.46),n.y*.5+.5);
  vec3 r=c*light+vec3(1.,.95,.88)*spec*pow(max(0.,dot(n,h)),shine)+vec3(.3,.42,.52)*pow(1.-max(0.,dot(n,v)),3.5)*.4+emit;
  r=r/(1.+r*.25);o=vec4(sqrt(r)*a,a);}`;
 const prog=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,FS]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h));gl.attachShader(prog,h)}
 gl.bindAttribLocation(prog,0,'p');gl.bindAttribLocation(prog,1,'n');gl.linkProgram(prog);gl.useProgram(prog);
 const U={};for(const k of['V','M','Q','taper','eye','col','alpha','glow','time','kind','tex'])U[k]=gl.getUniformLocation(prog,k);

 // --- shapes
 function mesh(pos,nor,idx){const a=gl.createVertexArray();gl.bindVertexArray(a);[pos,nor].forEach((d,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(d),gl.STATIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,0,0)});gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx),gl.STATIC_DRAW);return{a,n:idx.length}}
 // Surface of revolution around y: f(t) gives [radius, height]
 function lathe(f,rings,seg){const P=[],N=[],I=[];for(let i=0;i<=rings;i++){const t=i/rings,[r,y]=f(t),[r0,y0]=f(Math.max(0,t-.004)),[r1,y1]=f(Math.min(1,t+.004)),dr=r1-r0,dy=y1-y0,l=Math.hypot(dr,dy)||1;for(let j=0;j<=seg;j++){const a=j/seg*2*Math.PI,c=Math.cos(a),s=Math.sin(a);P.push(r*c,y,r*s);N.push(dy/l*c,-dr/l,dy/l*s);if(i<rings&&j<seg){const k=i*(seg+1)+j;I.push(k,k+seg+1,k+1,k+1,k+seg+1,k+seg+2)}}}return mesh(P,N,I)}
 const ball=lathe(t=>[Math.sin(t*Math.PI),-Math.cos(t*Math.PI)],24,32),bead=lathe(t=>[Math.sin(t*Math.PI),-Math.cos(t*Math.PI)],8,12),tube=lathe(t=>[1,t],1,10),thread=lathe(t=>[1,t],1,4),belly=lathe(t=>[Math.pow(Math.sin(Math.PI*Math.pow(t,.8)),.72)*(1-.18*t),t],32,32),
  sheet=mesh([0,0,-1,1,0,-1,1,0,1,0,0,1],[0,1,0,0,1,0,0,1,0,0,1,0],[0,1,2,0,2,3]),floor=mesh([-1,0,-1,1,0,-1,1,0,1,-1,0,1],[0,1,0,0,1,0,0,1,0,0,1,0],[0,1,2,0,2,3]),card=mesh([-1,-1,0,1,-1,0,1,1,0,-1,1,0],[0,0,1,0,0,1,0,0,1,0,0,1],[0,1,2,0,2,3]);
 // Wing outline and veins: alpha is the membrane, green the veins
 {const c=document.createElement('canvas');c.width=1024;c.height=440;const x=c.getContext('2d'),shape=()=>{x.beginPath();x.moveTo(4,205);x.bezierCurveTo(170,60,560,10,860,70);x.bezierCurveTo(1010,105,1050,230,960,320);x.bezierCurveTo(820,430,520,440,330,390);x.bezierCurveTo(200,350,170,270,4,235);x.closePath()};
  shape();x.fillStyle='#000';x.fill();x.save();shape();x.clip();x.strokeStyle='#0f0';x.lineCap='round';shape();x.lineWidth=13;x.stroke();x.lineWidth=6;
  for(const v of[[4,212,250,110,600,60,900,95],[4,216,300,150,650,120,1000,170],[4,220,300,215,680,205,1005,235],[4,224,300,270,640,290,935,335],[4,228,240,300,440,360,640,425]]){x.beginPath();x.moveTo(v[0],v[1]);x.bezierCurveTo(...v.slice(2));x.stroke()}
  x.lineWidth=5;for(const[a,b,d,e]of[[430,152,440,214],[690,212,700,288],[470,222,480,276]]){x.beginPath();x.moveTo(a,b);x.lineTo(d,e);x.stroke()}x.restore();
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)}

 // --- matrices (column major)
 const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
 const T=(x,y,z)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1],Sc=(x,y,z)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1],
  Rx=a=>{const c=Math.cos(a),s=Math.sin(a);return[1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]},Ry=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]},Rz=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1]},
  chain=(...m)=>m.reduce(mul),sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l)},mix=(a,b,t)=>a+(b-a)*t,mix3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),
  at=(m,p)=>[0,1,2,3].map(r=>m[r]*p[0]+m[4+r]*p[1]+m[8+r]*p[2]+m[12+r]);
 const KEY=unit([-.45,.85,.55]),SHADOW=[1,0,0,0,-KEY[0]/KEY[1],0,-KEY[2]/KEY[1],0,0,0,1,0,0,.004,0,1];
 const HOME={yaw:-.6,pitch:.37,zoom:1},cam={...HOME,touched:false};let view,eye=[0,0,0],body=T(0,0,0),list=[],drops=[],sway=0;
 const put=(m,M,col,kind=0,o={})=>list.push({m,M,col,kind,taper:1,alpha:1,cast:true,...o});
 const orb=(p,r,col,kind,rot,o)=>put(Math.max(...[r].flat())<.15?bead:ball,chain(body,T(...p),rot||Sc(1,1,1),Sc(...(r.length?r:[r,r,r]))),col,kind,o);
 // Tapered limb from a to b
 function limb(a,b,r0,r1,col,o){const y=sub(b,a),d=unit(y),u=unit(cross(Math.abs(d[1])>.9?[1,0,0]:[0,1,0],d)),v=cross(u,d);put(r0<.02?thread:tube,mul(body,[u[0]*r0,u[1]*r0,u[2]*r0,0,y[0],y[1],y[2],0,v[0]*r0,v[1]*r0,v[2]*r0,0,...a,1]),col,0,{taper:r1/r0,...o})}
 const TAN=[.62,.4,.2],LEG=[.52,.33,.17],DARK=[.24,.15,.09],PALE=[.86,.68,.44];
 const LEGS=[[[-.35,.98,.26],[-.7,1.06,.64],[-.98,.44,.8],[-1.2,.02,.9]],[[0,.9,.32],[.02,1.04,.92],[-.03,.42,1.2],[-.12,.02,1.42]],[[.32,.92,.28],[.74,1.1,.78],[1.12,.46,1.02],[1.46,.02,1.16]]],WASH=[[-.35,.98,.26],[-.8,.72,.46],[-1.26,.8,.3],[-1.42,1.38,.2]];
 const HAIRS=[];for(let i=0;i<34;i++){const a=i*2.399,r=.2+.75*Math.sqrt((i+.5)/34),x=r*Math.cos(a),z=r*Math.sin(a),y=Math.sqrt(Math.max(.05,1-x*x-z*z));HAIRS.push([x,y,z])}

 function build(q){list=[];drops=[];const t=q.t,L=q.lift,e=q.eat,g=q.groom,rub=Math.sin(t*15)*g,breathe=Math.sin(t*1.7)*.012;
  // Where the body is: standing, or circling with a bank into the turn
  const f=Math.PI/2+q.trip*1.5,head=Math.atan2(Math.cos(f),Math.sin(f)),x=L*.95*Math.cos(f),z=L*.85*Math.sin(f),y=L*(.78+.2*Math.sin(q.trip*2.3))+breathe*(1-L);
  body=chain(T(x,y,z),Ry(head*L),T(0,1.2,0),Rx(-.34*L),Rz(-.16*L+.02*Math.sin(t*3)*L),T(0,-1.2,0));
  orb([0,1.26,0],[.64,.54,.5],TAN,10,Rz(.08));orb([.5,1.52,0],[.2,.12,.21],[.54,.34,.17]);
  put(belly,chain(body,T(.36,1.27,0),Rz(-Math.PI/2-.16+breathe),Sc(.52+breathe,1.85,.55+breathe)),TAN,1);
  limb([-.4,1.3,0],[-.75,1.33,0],.2,.17,LEG);orb([-.86,1.34,0],[.34,.41,.46],[.64,.42,.22],3);
  for(const s of[-1,1]){orb([-.94,1.4,s*.3],[.265,.35,.2],[.86,.16,.1],2,Ry(s*.22));
   for(const p of[[-.8,1.74,.1],[-.7,1.72,.17],[-.93,1.73,.07],[-.6,1.6,.22]])limb([p[0],p[1]-.03,s*p[2]],[p[0]+.06,p[1]+.17,s*(p[2]+.07)],.011,.002,DARK);
   // Antenna and feathery arista
   const w=Math.sin(t*2.3+s)*.012+rub*.04*s,B=[-1.31,1.38+w,s*.12],A=[-1.56,1.6+w*2,s*.24];limb([-1.15,1.5,s*.08],[-1.27,1.47+w,s*.11],.045,.04,LEG);orb(B,[.055,.105,.06],PALE,0,Rz(-.25));limb([-1.33,1.44+w,s*.13],A,.012,.004,DARK);
   for(let i=1;i<5;i++){const m=mix3([-1.33,1.44+w,s*.13],A,i/5);limb(m,[m[0]-.09,m[1]+.01,m[2]+s*.02],.006,.002,DARK);limb(m,[m[0]+.01,m[1]+.1,m[2]+s*.02],.006,.002,DARK)}
   limb([.42,1.25,s*.42],[.56,1.2,s*.58],.018,.014,PALE);orb([.58,1.19,s*.6],.05,PALE);
   LEGS.forEach((P,k)=>{const tuck=[[0,0,0],[.12,-.2,.2],[.52,-.36,.16],[.9,-.42,.08]],p=P.map((v,i)=>{let a=k===0?mix3(v,WASH[i],g):v;if(k===0&&i>1)a=[a[0]+rub*.05*s*(i-1),a[1]+rub*.09*s*(i-1),a[2]];a=mix3(a,P[0].map((h,j)=>h+tuck[i][j]),L);return[a[0],a[1],a[2]*s]});
    const m=mix3(p[2],p[3],.5);m[1]-=.05*(1-L);limb(p[0],p[1],.095,.06,LEG);limb(p[1],p[2],.055,.036,LEG);limb(p[2],m,.034,.024,LEG);limb(m,p[3],.024,.014,DARK);orb(p[0],.105,TAN);orb(p[1],.062,LEG);orb(p[2],.038,LEG);
    limb(p[3],[p[3][0]-.06,p[3][1]+.01,p[3][2]+.03*s],.011,.003,DARK);for(let i=1;i<5;i++){const h=mix3(p[1],p[2],i/5);limb(h,[h[0]+.05,h[1]-.06,h[2]+s*.05],.007,.002,DARK,{cast:false})}})}
  for(const h of HAIRS){const b=[h[0]*.6,1.26+h[1]*.5,h[2]*.47];limb(b,[b[0]+.09,b[1]+.13+h[1]*.05,b[2]+h[2]*.08],.01,.002,DARK,{cast:false})}
  // Food, and the feeding tube that unfolds toward it
  const n=q.foods.length;q.foods.forEach((d,i)=>{const r=.1+d.hz/2100,p=[-1.5-(i?.06:0),0,i?(i%2?1:-1)*(.42+.34*((i-1)>>1)):0];drops.push({k:d.k,p:[p[0],r*.5,p[2]],r});list.push({m:ball,M:chain(T(...p),Sc(r*1.3,r*.75,r*1.3)),col:d.col,kind:5,taper:1,alpha:1,cast:true})});
  const sip=Math.sin(t*9)*.02*e,P0=[-.95,1.02,0],P1=mix3([-1.08,.93,0],[-1.2,.66,0],e),P2=mix3([-.94,.88,0],[-1.47,.17+sip,0],e);
  limb(P0,P1,.11,.085,LEG);orb(P1,.085,LEG);limb(P1,P2,.07,.05,[.8,.58,.35]);orb(P2,[mix(.07,.12,e),mix(.05,.045,e),mix(.08,.12,e)],PALE);
  // Dust clings to the antennae and falls while they are cleaned
  for(let i=0;i<q.dust/6;i++){const h=k=>{const v=Math.sin(i*k)*43758.5;return v-Math.floor(v)},u=h(3.1),fall=g>.2&&i%3===0?(t*.55+u)%1:0,s=i%2?1:-1;orb([-1.32-h(5.7)*.24-fall*.15,1.34+h(7.3)*.3-fall*fall*1.25,s*(.06+h(9.9)*.2)],(.011+.012*u)*(1-fall*.6),i%2?[.85,.82,.77]:[.66,.63,.58],0,null,{cast:false})}
 }
 function wings(q){const L=q.lift,out=[];for(const s of[-1,1]){const one=(flap,alpha)=>out.push({m:sheet,M:chain(body,T(.08,1.7,s*.2),Rx(-s*mix(.1,flap,L)),Ry(-s*mix(.3,1.28,L)),Rz(mix(.0,.05,L)),Rx(s*mix(.2,.25,L)),Sc(2.02,1,s*.44)),col:[1,1,1],kind:4,taper:-1,alpha,side:s});
   if(L<.02)one(0,1);else{for(let i=0;i<9;i++)one(-.7+i*.22,.18*L);one(.2+Math.sin(q.t*47)*.85,mix(1,.6,L))}}
  const z=o=>{const c=at(mul(view,o.M),[.5,0,0]);return c[3]};return out.sort((a,b)=>z(b)-z(a))}
 // Normals need the inverse transpose; its scale does not matter because the shader normalizes
 function normals(m){const a=[m[0],m[1],m[2]],b=[m[4],m[5],m[6]],c=[m[8],m[9],m[10]],d=cross(b,c),s=a[0]*d[0]+a[1]*d[1]+a[2]*d[2]<0?-1:1;return[...d,...cross(c,a),...cross(a,b)].map(v=>v*s)}
 let bound=null;function draw(o){if(bound!==o.m){gl.bindVertexArray(o.m.a);bound=o.m}if(o.kind<6||o.kind>8)gl.uniformMatrix3fv(U.Q,false,normals(o.M));gl.uniformMatrix4fv(U.M,false,o.M);gl.uniform3fv(U.col,o.col);gl.uniform1i(U.kind,o.kind);gl.uniform1f(U.taper,o.taper);gl.uniform1f(U.alpha,o.alpha);gl.drawElements(gl.TRIANGLES,o.m.n,gl.UNSIGNED_SHORT,0)}

 return{cam,
  draw(q){const r=Math.min(1.75,devicePixelRatio||1)*(q.detail||1),w=Math.round(canvas.clientWidth*r),h=Math.round(canvas.clientHeight*r);if(!w||gl.isContextLost())return;if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   gl.useProgram(prog);sway=cam.touched||q.still?sway:Math.sin(q.t*.3)*.16;const yaw=cam.yaw+(cam.touched?0:sway),d=(6.5+q.lift*1.1)/cam.zoom,aim=[-.02+.12*(1-q.lift),.86+.52*q.lift,0],cp=Math.cos(cam.pitch);
   eye=[aim[0]+d*Math.sin(yaw)*cp,Math.max(.12,aim[1]+d*Math.sin(cam.pitch)),aim[2]+d*Math.cos(yaw)*cp];const zz=unit(sub(eye,aim)),xx=unit(cross([0,1,0],zz)),yy=cross(zz,xx),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
   const look=[xx[0],yy[0],zz[0],0,xx[1],yy[1],zz[1],0,xx[2],yy[2],zz[2],0,-dot(xx,eye),-dot(yy,eye),-dot(zz,eye),1],F=1/Math.tan(.31),N=.5,Z=40;view=mul([F*h/w,0,0,0,0,F,0,0,0,0,(Z+N)/(N-Z),-1,0,0,2*Z*N/(N-Z),0],look);
   build(q);gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
   gl.uniformMatrix4fv(U.V,false,view);gl.uniform3fv(U.eye,eye);gl.uniform1f(U.glow,q.glow);gl.uniform1i(U.tex,0);
   gl.depthMask(false);draw({m:floor,M:Sc(4.6,1,4.6),col:[1,1,1],kind:6,taper:-1,alpha:1});
   const W=wings(q),dark=.42-.2*q.lift;gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR);for(const o of list)if(o.cast)draw({...o,M:mul(SHADOW,o.M),kind:7,alpha:dark});gl.disable(gl.STENCIL_TEST);
   gl.depthMask(true);for(const o of list)draw(o);gl.depthMask(false);for(const o of W)draw(o);
   if(q.glow>.02){const c=at(body,[-.78,1.56,0]);draw({m:card,M:mul([xx[0],xx[1],xx[2],0,yy[0],yy[1],yy[2],0,zz[0],zz[1],zz[2],0,c[0]+zz[0]*.5,c[1]+zz[1]*.5,c[2]+zz[2]*.5,1],Sc(.75,.75,1)),col:[1,1,1],kind:8,taper:-1,alpha:.5*q.glow})}gl.depthMask(true)},
  // Screen position (in CSS pixels) of a spot on the fly
  spot(k){const p=k==='touch'?at(body,[-1.36,1.46,0]):k==='mouth'?[-1.5,.2,0]:drops.find(d=>d.k===k)?.p;if(!p||!view)return null;const c=at(view,p);return[(c[0]/c[3]+1)/2*canvas.clientWidth,(1-c[1]/c[3])/2*canvas.clientHeight]},
  drops:()=>drops.map(d=>d.k),turn(a,b){if(!cam.touched){cam.yaw+=sway;cam.touched=true}cam.yaw+=a;cam.pitch=Math.max(-.02,Math.min(1.45,cam.pitch+b))},zoom:k=>cam.zoom=Math.max(.7,Math.min(2.4,cam.zoom*k)),reset(){Object.assign(cam,HOME,{touched:false})}}
}
