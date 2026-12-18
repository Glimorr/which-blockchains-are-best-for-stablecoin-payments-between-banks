import * as T from './assets/vendor/three.module.min.js';
/* A payment as a packet of light. The geometry is illustrative, the numbers are in HTML. */
const tau=2*Math.PI,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,smooth=x=>(x=clamp(x),x*x*(3-2*x));
const glslV=`
varying vec3 vN,vV,vP;
varying vec2 vU;
void main(){
 vec4 mv=modelViewMatrix*vec4(position,1.);
 vV=-mv.xyz; vN=normalMatrix*normal; vP=position; vU=uv;
 gl_Position=projectionMatrix*mv;
}`;
const glslF=`
varying vec3 vN,vV,vP;
varying vec2 vU;
uniform float uT,uIx,uPick,uSun,uLight;
float band(float v,float center,float w){float a=(v-center)/w;return exp(-a*a);}
void main(){
 vec3 N=normalize(vN),V=normalize(vV);
 if(!gl_FrontFacing)N=-N;
 vec3 R=reflect(-V,N);
 float f=1.-abs(dot(N,V));
 float rim=pow(f,3.1);
 float a=vU.x*6.283185;
 float k=uT*.28+uIx*.21;
 float phi=dot(R,normalize(vec3(.71,.69,.5)))+.17*sin(a*2.+k);
 float y=R.y+.22*R.x+.095*sin(3.*a+k);
 float q=R.x-.35*R.y+.12*sin(k+a);
 float key=band(y,.51,.21)*.66+band(y,.62,.032)*.45+band(y,-.68,.065)*.67;
 float rail=band(phi,-.48,.26)*.44+band(phi,-.63,.032)*.59+band(q,.17,.09)*.43;
 float st=band(q,-.50,.28)*.34+band(q,-.42,.023)*.43+band(phi,.77,.12)*.53;
 float light=.5+.5*sin(a*2.+1.1+uT*.38+uIx*.22);
 float wall=pow(abs(2.*vU.y-1.),2.);
 float sheen=smoothstep(.4,.9,sin(a*3.+uIx*.64-uT*.44));
 vec3 dark=vec3(.091,.046,.19),mid=vec3(.44,.24,.84);
 vec3 col=mix(dark,mid,.18+.42*light+.27*sheen+.045*uLight);
 col+=vec3(.32,.23,.52)*(R.y+.65)*.65;
 col+=vec3(.6,.47,.98)*rail+vec3(.88,.78,1.)*key*.79+vec3(.49,.56,1.)*st;
 col+=vec3(.35,.23,.65)*rim;
 col=pow(max(col,vec3(.0)),vec3(1.32));col+=vec3(.31,.22,.43)*band(vU.y,.21,.028);
 col=mix(col,vec3(.044,.02,.105)+col*.56, .63*band(vU.y,.18,.04));
 float ticks=pow(max(0.,cos(a*120.)),5.)*.49+pow(max(0.,cos(a*24.)),18.)*.35;
 col+=ticks*band(vU.y,.13,.055)*vec3(.81,.74,1.);
 if(uSun<.5){
  col+=vec3(.44,.49,.06)*pow(max(0.,cos(a-1.4-uT*.32+uIx*.16)),8.)*.42;
  col=mix(col,vec3(.78,.94,.12)*(.56+.42*light)+vec3(.84,1.,.45)*(rail+st+key+rim),uPick);
 }else{
  float L=dot(N,normalize(vec3(-.49,.80,.57)))*.5+.5;
  float edge=pow(f,.58);
  col=mix(vec3(.41,.51,.018),vec3(.86,1.,.09),smoothstep(.12,.67,L));
  col+=.28*vec3(.73,.84,.17)*band(L,.97,.13);
  col+=vec3(.68,.83,.13)*edge*edge;
  col+=vec3(1.,1.,.88)*(band(R.y-.4*R.x,.90,.12)*.81+band(R.y,-.66,.051)*.22+rim*.76);
  col=mix(col,vec3(.95,1.,.60),.56*band(f,.72,.08));
  col+=pow(max(0.,dot(R,normalize(vec3(-.25,.66,.7)))),48.)*.76;
 }
 gl_FragColor=vec4(col,1.);
}`;
// Rounded lens rims. Multiple stations share one indexed profile.
function aperture(){
 const ring=new T.BufferGeometry(),pos=[],tex=[],index=[];
 const pr=[[-.085,1.18],[-.085,1.39],[-.079,1.419],[-.064,1.438],[-.035,1.45],[.035,1.45],[.064,1.438],[.079,1.419],[.085,1.39],[.085,1.18],[.079,1.15],[.052,1.128],[.027,1.12],[-.027,1.12],[-.052,1.128],[-.079,1.15]];
 const n=pr.length,m=160;
 for(let i=0;i<=m;i++){
  const a=tau*i/m,Y=Math.cos(a),Z=Math.sin(a),rad=1/Math.pow(Math.pow(Math.abs(Y),3.65)+Math.pow(Math.abs(Z),3.65),1/3.65);
  for(let j=0;j<n;j++){
   const [x,r]=pr[j],a0=i*n+j,a1=i*n+(j+1)%n;
   pos.push(x,Y*rad*r,Z*rad*r);tex.push(i/m,j/n);
   if(i<m)index.push(a0,a0+n,a1,a1,a0+n,a1+n);
  }
 }
 ring.setIndex(index);ring.setAttribute('position',new T.Float32BufferAttribute(pos,3));ring.setAttribute('uv',new T.Float32BufferAttribute(tex,2));ring.computeVertexNormals();
 return ring;
}
function haze(){
 let c=document.createElement('canvas');c.width=c.height=128;let g=c.getContext('2d'),s=g.createRadialGradient(64,64,0,64,64,64);
 s.addColorStop(0,'rgba(238,255,64,.62)');s.addColorStop(.38,'rgba(219,255,48,.15)');s.addColorStop(1,'rgba(187,255,44,0)');g.fillStyle=s;g.fillRect(0,0,128,128);
 return new T.CanvasTexture(c);
}
export function mountAtlas(state){
 const root=document.documentElement,host=document.querySelector('#rail-canvas'),slots=[...document.querySelectorAll('[data-scene]')];
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power',preserveDrawingBuffer:false});
 renderer.setClearColor(0,0);const canvas=renderer.domElement;
 host.replaceChildren(canvas);
 const camera=new T.PerspectiveCamera(32,1,.1,80);camera.position.z=13.6;camera.lookAt(0,0,0);
 const scene=new T.Scene(),model=new T.Group(),body=new T.Group();scene.add(model);model.add(body);
 const time={value:0},paper={value:0};
 const glass=(i,sun=0)=>new T.ShaderMaterial({vertexShader:glslV,fragmentShader:glslF,side:T.DoubleSide,uniforms:{uT:time,uIx:{value:i},uPick:{value:0},uSun:{value:sun},uLight:paper}});
 const shared=aperture(),lenses=[];
 for(let i=0;i<16;i++){let l=new T.Mesh(shared,glass(i));l.rotation.order='ZXY';body.add(l);lenses.push(l)}
 const ball=new T.Mesh(new T.SphereGeometry(.51,64,44),glass(0,1));body.add(ball);
 const spriteTexture=haze(),glow=new T.Sprite(new T.SpriteMaterial({transparent:true,map:spriteTexture,opacity:.83,depthWrite:false,blending:T.AdditiveBlending}));glow.scale.setScalar(2.85);ball.add(glow);
 // Fine moving bundles follow the payment axis. Only their phase moves with time.
 const fibers=[],bands=[];
 function path(points,mat,owner=body,loop=false){
  const geo=new T.BufferGeometry().setFromPoints(points),line=loop?new T.LineLoop(geo,mat):new T.Line(geo,mat);owner.add(line);return line;
 }
 for(let i=0;i<31;i++){
  let a=tau*i/31,points=[];
  for(let j=0;j<=104;j++){
   let u=j/104,x=(u-.5)*9.8,r=.13+.285*(.5+.5*Math.cos(6.283*u))+.043*Math.sin(a*5+u*6)+2.25*Math.pow(Math.abs(2*u-1),7);
   let angle=a+x*.78+Math.sin(x*1.8+a*3)*.18;
   points.push(new T.Vector3(x,r*Math.cos(angle),r*Math.sin(angle)));
  }
  let material=new T.LineBasicMaterial({color:i%6?0xb79eff:0xeeff8d,transparent:true,depthWrite:false,opacity:.26});
  fibers.push(path(points,material));
 }
 const bright=new T.LineBasicMaterial({color:0xe8ff6b,transparent:true,opacity:.92});
 const track=path([new T.Vector3(-4.75,0,0),new T.Vector3(4.75,0,0)],bright);
 for(let i=0;i<4;i++){
  let pts=[];
  for(let j=0;j<220;j++){
   const a=tau*j/220;
   pts.push(new T.Vector3(Math.cos(a)*(3.69+i*.15),Math.sin(a)*(2.18+i*.21),0));
  }
  let line=path(pts,new T.LineBasicMaterial({color:0xb199fa,transparent:true,opacity:.22,depthWrite:false}),model,true);
  line.rotation.set(.35+i*.16,i*.25,i%2?.36:-.16);bands.push(line);
 }
 const beads=new T.InstancedMesh(new T.SphereGeometry(1,10,7),new T.MeshBasicMaterial({color:0xf2ff93}),32);
 const dummy=new T.Object3D();body.add(beads);beads.frustumCulled=false;
 let seed=933;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const stars=[];for(let i=0;i<610;i++){let a=rand()*tau,r=Math.sqrt(rand())*3.82;stars.push(new T.Vector3(Math.sin(a)*r,Math.cos(a)*r,(rand()-.5)*3.4))}
 const dust=new T.Points(new T.BufferGeometry().setFromPoints(stars),new T.PointsMaterial({size:.017,color:0xdac5ff,depthWrite:false,transparent:true,opacity:.59}));scene.add(dust);
 let raf=0,last=0,clock=0,visible=true,broken=false,camShift=0,spin=0,drag=0,px=0,py=0,dragging=null,liveScene=-1,smFit=0,smStep=0,smRoute=1,smFee=0,smReplay=0,smNet=0,first=true;
 function resize(){
  let w=Math.min(1040,Math.ceil(innerWidth*(innerWidth<801?.97:.53))),dpr=Math.min(devicePixelRatio,innerWidth<801?1.35:1.5,1210/w);
  renderer.setPixelRatio(dpr);renderer.setSize(w,w,false);host.style.width=host.style.height=w+'px';host.w=w;schedule();
 }
 const input=e=>{px=(e.clientX/innerWidth-.62);py=(e.clientY/innerHeight-.5);if(dragging&&dragging.id===e.pointerId){drag=dragging.start+(e.clientX-dragging.x)*.011}};
 const end=()=>{dragging=null};const down=e=>{if(e.button!==0||state.paused)return;dragging={x:e.clientX,start:drag,id:e.pointerId};e.currentTarget.setPointerCapture(e.pointerId)};
 slots.forEach(s=>s.addEventListener('pointerdown',down));
 let dirty=true,layout;
 function schedule(){dirty=true;request()}
 function request(){if(!raf&&!document.hidden&&!broken)raf=requestAnimationFrame(frame)}
 function rectData(){
  const half=(innerHeight+document.querySelector('.nav').offsetHeight)*.5;
  const p=slots.map((s,i)=>{
    const r=s.getBoundingClientRect(),m=innerWidth<801;
    if(!m){
      let opacity=1-smooth((Math.abs(r.top+r.height*.5-half)-.41*r.height)/(.28*r.height));
      if(r.top+r.height*.5>half)opacity=1;
      const value=opacity.toFixed(2);if(s.parentNode.style.getPropertyValue('--label')!==value)s.parentNode.style.setProperty('--label',value);
    }
    return {i,x:r.left+r.width*.5,y:r.top+r.height*.5,w:Math.min(r.width*1.16,r.height*(m?1.31:1.38)),h:r.height};
  });
  let k=0;while(k<p.length-1&&p[k+1].y<half)k++;
  const a=p[k],b=p[Math.min(k+1,p.length-1)],gap=b.y-a.y,f=clamp((half-a.y)/Math.max(gap,1));
  const near=p.reduce((x,y)=>Math.abs(y.y-half)<Math.abs(x.y-half)?y:x,p[0]);
  const diff=(half-near.y)/Math.max(1,near.h);
  const split=innerWidth<801||a===b||b.i===7||a.i===6||a.y>half||slots[k].closest('section').querySelector('details[open]')||state.paused;
  if(split){
   const phase=clamp(near.i+clamp(diff,-.75,.75)*.55,0,7);
   return {aX:near.x,aY:near.y,w:near.w,phase,near,diff,fade:1-smooth((Math.abs(diff)*near.h-innerHeight*.4)/Math.max(near.h*.45,40))};
  }
  // Travel the same route in either direction. On crossovers the model contracts into
  // the space between the two text columns, then opens on the opposite side.
  const cross=Math.abs(a.x-b.x)>innerWidth*.2, midline=slots[k].closest('section').getBoundingClientRect().bottom;
  const pivot=clamp((midline-a.y)/Math.max(1,gap)),seam=clamp((f-pivot+.14)/.28);
  const dx=cross?smooth(seam):smooth(f);
  const phase=k+mix(f,smooth(f),.3);
  const depth=Math.sin(Math.PI*f)**2;
  const t=cross?1-.85*(1-smooth((Math.abs(f-pivot)-.018)/.23)):1-(k===0?.44:.24)*depth;
  const wave=Math.sin(tau*f)*Math.min(gap*.055,56);
  const y=half-wave;
  return {aX:mix(a.x,b.x,dx),aY:y,w:mix(a.w,b.w,f)*t,phase,near,diff,fade:1};
 }
 function frame(now){
  raf=0;if(document.hidden||broken)return;
  const dt=Math.min(.075,(now-(last||now))*.001);last=now;
  if(!state.paused)clock+=dt;
  if(dirty||!layout){layout=rectData();dirty=false}
  let {aX,aY,w,phase:p,near,diff,fade}=layout;
  const inside=aY+w*.5>0&&aY-w*.5<innerHeight;if(state.paused){host.hidden=true;return}
  host.hidden=!inside;if(!inside)return;
  const id=near.i;
  const params=(a)=>{let i=Math.min(6,Math.floor(p));return mix(a[i],a[i+1],smooth(p-i))};
  const wt=(k)=>smooth(1-Math.abs(p-k));
  const t=clock,rate=first||state.paused?1:1-Math.exp(-dt*6.8);
  smFit=mix(smFit,state.fit,rate);smStep=mix(smStep,state.step,rate);smReplay=mix(smReplay,state.replay,rate);
  smRoute=mix(smRoute,state.direction,rate);smNet=mix(smNet,state.net,rate);smFee=mix(smFee,state.fee,rate);
  spin=mix(spin,drag+state.angle+px*.32,rate);camShift=mix(camShift,py*.42,rate);
  time.value=t;paper.value=params([0,1,1,0,1,1,0,0]);
  const mobile=innerWidth<801,d=Math.sin(p*tau)*.32;
  let zoom=params([mobile ? .98 : .94,.96,.99,.99,.96,1,.99,1.02])*(mobile?1:1.015);
  let focus=wt(2),reverse=wt(6);
  let spinX=params([.45,1.75,3.08,4.85,6.4,7.52,9.68,10.84])+t*.156;
  let incline=params([.655,.2,-.12,-.38,-1.02,-.07,.51,.85]);
  let turn=params([.52,1.15,.48+.235*smStep,.74,1.025,.54,.67,1.32]);
  body.rotation.set(spinX+spin*.7,turn+Math.sin(t*.57)*.072+spin*.47+d*.36,incline+camShift*.41+Math.sin(t*.39)*.055,'ZYX');
  model.rotation.x=camShift*.7+.05*Math.sin(t*.42);
  model.position.y=.074*Math.sin(.87*t);model.scale.setScalar(zoom);
  camera.position.set(.36*Math.sin(t*.51)+d*.63,.68*Math.sin(t*.32)+camShift,13.65-1.08*Math.sin(Math.PI*(p%1))**2-(.65+.5*smStep)*focus);
  camera.lookAt(0,0,0);
  dust.rotation.z=t*.022+p*.13;dust.material.color.set(paper.value>.5?0x846ca6:0xcebcfe);
  bands.forEach((line,i)=>{line.rotation.z=t*(i%2?.045:-.034)+incline+i*.23;line.rotation.x=.56+.27*Math.cos(i+t*.17)+i*.15;line.material.opacity=(.12+.10*Math.cos(i+t*.3))*(1+.45*paper.value);line.material.color.set(paper.value>.5?0x6543a3:0xc4b4ff)});
  const count=16,slide=t*.88,transit=t*.19%1;
  let targetX=params([.295*Math.sin(t*1.05),.48*Math.cos(t),-2.21+smStep*1.105,-1.97+smReplay*1.97,.25*Math.sin(t*1.15),1.22*(2*smNet-1),smRoute*(4.35*smooth(transit)-2.175),.22*Math.cos(t)]);
  ball.position.set(targetX,0,0);ball.scale.setScalar(params([1.01,.78,.8,.78,.98,.8,.76*smooth(Math.min(transit,1-transit)*12),1.27]));
  const lane=state.fit===3?1:state.fit===1?2:3;
  for(let i=0;i<count;i++){
   const l=lenses[i],u=i/15,side=i<8?-1:1,j=i%8,v=i<8?7-i:i-8;
   const life=Math.min(4,Math.floor(i/3)),tri=Math.min(2,Math.floor(i/5)),test=Math.floor(i/4);
   const cluster=Math.min(lane-1,Math.floor(u*(lane-.01)));
   const x=params([side*(1.42+.175*v),(u-.5)*(3.15+.4*smFit)+(.65*(cluster-(lane-1)/2)),(life-2)*1.105+(i-life*3-1)*.155,(tri-1)*1.97+(i-tri*5-2)*.163,side*(1.15+v*.195),(test-1.5)*1.48+(i%4-1.5)*.148,(tri-1)*2+(i-tri*5-2)*.155, (u-.5)*3.21]);
   let scale=params([1.035-.043*v,.76+.21*Math.sin(Math.PI*u),.68+.205*Math.max(0,1-Math.abs(smStep-life)),.75+.25*clamp(smReplay-tri+1),side>0?.96-.35*smFee:.96,.67+.18*(test<2?1:smNet),.77+.13*Math.sin(tri*Math.PI*.5),1.18-Math.abs(u-.5)*.56]);
   let lift=params([.04*Math.cos(v*.56),.18*Math.sin(t+u*5+smFit*1.66),0,0,0,0,0,0]);
   l.position.set(x,lift,0);l.scale.set(1,scale,scale);
   l.rotation.x=params([side*(.18+v*.123),i*.145+smFit*.37,life*.29,tri*.41+u*.19,side*(.22+v*(.085+smFee*.01)),test*.35,tri*-.28,i*.117])+.11*Math.sin(i*.2+t);
   l.rotation.y=wt(1)*.18*Math.sin((u-.5)*4+smFit*.48)+wt(7)*(u-.5)*.41;
   const picked=params([0,.08*(i%5===3),i%3===1?.82*clamp(1-Math.abs(life-smStep)):0,i%5===2?.84*clamp(smReplay-tri+1):0,i%8===1?.4:0,i%4===2?(test<2?.87:.87*smNet):0,i%5===2?.6*clamp(1-Math.abs(targetX/2-(tri-1))):0,0]);
   l.material.uniforms.uPick.value=picked;
  }
  const power=1+(wt(1)*.55);
  for(let i=0;i<fibers.length;i++){
   let l=fibers[i];l.rotation.x=t*.22+(i/31)*Math.sin(t*.65)*.45;l.scale.set(1,power,power);l.material.opacity=(i%6?.22:.51)*(.72+.26*Math.sin(t*1.06+i*1.82));
   l.material.color.set(paper.value>.5?(i%6?0x6834b3:0x5638ae):(i%6?0xbda5ff:0xefffb6));
  }
  bright.color.set(paper.value>.5?0x6743a6:0xe8ff6b);
  for(let i=0;i<beads.count;i++){
    let a=i*7.37+slide,x=((t*(.8+i%4*.23)+i*5.12)%8.2-4.1)*(state.direction===-1&&id===6?-1:1),r=.14+.09*(i%4)+Math.pow(x*.24,6)*.72;
    dummy.position.set(x,r*Math.cos(a+x*.51),r*Math.sin(a+x*.51));
    dummy.scale.set(.064,.013,.013).multiplyScalar(1-(Math.abs(x)/4.1)**4);dummy.updateMatrix();beads.setMatrixAt(i,dummy.matrix);
  }beads.instanceMatrix.needsUpdate=true;
  const drawW=Math.min(w,innerWidth*1.1);
  host.style.transform='translate3d('+(aX-drawW*.5).toFixed(2)+'px,'+(aY-drawW*.5).toFixed(2)+'px,0) scale('+(drawW/host.w).toFixed(5)+')';
  host.style.opacity=String(fade);host.dataset.scene=id;host.dataset.phase=p.toFixed(3);
  if(fade>.008){renderer.render(scene,camera);if(first){first=false;root.classList.add('gl');slots[0].classList.add('has-3d')}}
  if(!state.paused&&fade>.008)request();
 }
 const loss=e=>{e.preventDefault();broken=true;host.hidden=true;root.classList.remove('gl');document.dispatchEvent(new Event('atlas-fallback'));slots[0].classList.remove('has-3d');cancelAnimationFrame(raf);raf=0};
 const restore=()=>{broken=false;first=true;resize()};
 const evts=[[window,'scroll',schedule],[window,'resize',resize],[window,'pointermove',input],[window,'pointerup',end],[window,'pointercancel',end],[document,'visibilitychange',request],[document,'atlas-redraw',schedule],[canvas,'webglcontextlost',loss],[canvas,'webglcontextrestored',restore]];
 for(let [el,n,cb] of evts)el.addEventListener(n,cb,{passive:n!=='webglcontextlost'});
 const observer=new ResizeObserver(schedule);observer.observe(document.body);slots.forEach(s=>observer.observe(s));resize();
 addEventListener('pagehide',e=>{if(e.persisted)return;broken=true;observer.disconnect();cancelAnimationFrame(raf);for(let [el,n,cb] of evts)el.removeEventListener(n,cb);slots.forEach(s=>s.removeEventListener('pointerdown',down));scene.traverse(o=>{o.geometry?.dispose();o.material?.dispose()});spriteTexture.dispose();beads.dispose();renderer.dispose()});
}
