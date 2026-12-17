import * as THREE from './assets/vendor/three.module.min.js';
const el=document.querySelector('#rail-scene'),mount=document.querySelector('#rail-canvas');
if(el&&mount){try{
const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor(0,0);mount.append(renderer.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(37,1,.1,100);cam.position.set(8,7,10);cam.lookAt(0,0,0);
scene.add(new THREE.AmbientLight(0xffffff,1.6));const key=new THREE.DirectionalLight(0xe9d8ff,3);key.position.set(3,7,4);scene.add(key);
const group=new THREE.Group();scene.add(group);group.rotation.y=-.20;
const mat=(c,em=0)=>new THREE.MeshStandardMaterial({color:c,roughness:.42,metalness:.28,emissive:c,emissiveIntensity:em});
function box(w,h,d,x,y,z,m){let mesh=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);mesh.position.set(x,y,z);group.add(mesh);return mesh;}
const dark=mat(0x322646),edge=mat(0x8872b2),lime=mat(0xd8ed44,.28),rail=mat(0x9b85cc,.16),platform=mat(0x211933);
box(8.2,.12,4.3,0,-.57,0,platform);
for(let z of [-1.3,0,1.3]){box(6.2,.065,.075,0,-.28,z,rail);box(6.2,.04,.025,0,-.22,z+.13,edge);}
for(let x of [-3.3,3.3]){for(let i=0;i<3;i++){box(1.36,.24,3.2,x,-.29+i*.32,0,i===2?edge:dark);}for(let z of [-.95,0,.95])box(.95,.035,.23,x,.49,z,lime);}
const slab=box(1.32,.26,.95,-1.5,-.03,0,lime);const grid=new THREE.GridHelper(9,12,0x675486,0x403352);grid.position.y=-.65;group.add(grid);
let active=true,paused=false,raf=0,frame=0;function size(){const w=el.clientWidth,h=el.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();renderer.render(scene,cam);}new ResizeObserver(size).observe(el);size();
function draw(t){raf=0;if(!active||paused||document.hidden)return;const p=Math.max(0,Math.min(1,scrollY/(innerHeight*.9)));slab.position.x=-2.1+4.2*p+.12*Math.sin(t*.0015);group.rotation.y=-.20+.24*p;cam.position.set(8-p*1.1,7+p*.6,10);cam.lookAt(0,0,0);renderer.render(scene,cam);frame++;if(frame===1)el.classList.add('has-3d');raf=requestAnimationFrame(draw);}
function sync(){if(raf)cancelAnimationFrame(raf);raf=0;if(active&&!paused&&!document.hidden)raf=requestAnimationFrame(draw);}
new IntersectionObserver(es=>{active=es[0].isIntersecting;sync();},{threshold:0}).observe(el);document.addEventListener('atlas-motion',e=>{paused=e.detail;sync();});document.addEventListener('visibilitychange',sync);renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();active=false;sync();el.classList.remove('has-3d');mount.hidden=true;});sync();
}catch(e){mount.hidden=true;el.classList.remove('has-3d');}}
