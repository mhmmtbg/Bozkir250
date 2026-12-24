import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const $=i=>document.getElementById(i),root=document.documentElement,loaderEl=$('loader'),msg=$('msg'),V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const fail=t=>{loaderEl.hidden=false;loaderEl.classList.add('err');msg.textContent=t};
const nf=(x,d)=>x.toLocaleString('tr-TR',{maximumFractionDigits:d}),kgT=k=>k>=1?nf(k,2)+' kg':k*1e3>=10?nf(k*1e3,0)+' g':nf(k*1e3,1)+' g';
const BG={light:'#e5e5e5',dark:'#1a1a1a'};let renderer;
try{renderer=new T.WebGLRenderer({antialias:true,canvas:$('c'),powerPreference:'high-performance'})}catch(e){fail('Bu tarayıcıda WebGL açılamadı. Donanım hızlandırmayı açıp sayfayı yenile.');throw e}
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
const scene=new T.Scene();scene.background=new T.Color(BG.light);
{const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.03).texture;scene.environmentIntensity=.75}
const camera=new T.PerspectiveCamera(32,1,.05,80),controls=new OrbitControls(camera,$('c'));
controls.enableDamping=true;controls.dampingFactor=.07;controls.maxPolarAngle=Math.PI/2-.015;controls.autoRotateSpeed=1.1;controls.zoomSpeed=1.2;
const key=new T.DirectionalLight('#fff6ea',2.4),rim=new T.DirectionalLight('#dfeaff',1.1);scene.add(key,key.target,rim,new T.HemisphereLight('#ffffff','#8a8a86',.55));
key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.bias=-.0004;key.shadow.normalBias=.006;key.shadow.radius=3.5;
const floorMat=new T.ShadowMaterial({opacity:.16}),floor=new T.Mesh(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),floorMat);floor.receiveShadow=true;floor.position.y=-.001;
const contactMat=new T.MeshBasicMaterial({transparent:true,depthWrite:false,color:0,toneMapped:false}),contact=new T.Mesh(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),contactMat);contact.position.y=.0006;contact.renderOrder=-1;scene.add(floor,contact);
const ghost=new T.MeshBasicMaterial({color:'#7d8588',transparent:true,opacity:.09,depthWrite:false}),hot=new T.MeshStandardMaterial({color:'#ff5a14',roughness:.45,metalness:0,emissive:'#5a1600',transparent:true});
let dirty=true,wire=false,foreign=null,size=V(1,1,1);
/* ---- temas golgesi ---- */
function bakeContact(tris,box){const N=192,w=(box.max.x-box.min.x)*1.35+.3,d=(box.max.z-box.min.z)*1.35+.3,cx=(box.max.x+box.min.x)/2,cz=(box.max.z+box.min.z)/2,H=size.y*.42,g=new Float32Array(N*N),q=V();
 tris((a,b,c)=>{if(Math.min(a.y,b.y,c.y)>H)return;const s=Math.min(24,1+Math.ceil(Math.max(a.distanceTo(b),b.distanceTo(c),c.distanceTo(a))/Math.min(w,d)*N));for(let u=0;u<=s;u++)for(let v=0;v<=s-u;v++){q.copy(a).multiplyScalar(1-(u+v)/s).addScaledVector(b,u/s).addScaledVector(c,v/s);const k=1-q.y/H;if(k<=0)continue;const x=((q.x-cx)/w+.5)*N|0,z=((q.z-cz)/d+.5)*N|0;if(x>=0&&z>=0&&x<N&&z<N){const j=z*N+x,e=k*k*k;if(e>g[j])g[j]=e}}});
 const blur=(s,r)=>{for(const st of[1,N,1,N]){const o=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++){let t=0;for(let k=-r;k<=r;k++){const X=st===1?x+k:x,Y=st===1?y:y+k;if(X>=0&&Y>=0&&X<N&&Y<N)t+=s[Y*N+X]}o[y*N+x]=t/(2*r+1)}s=o}return s},f=blur(g,2),m=blur(g,8),px=new Uint8Array(N*N*4);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++)px[((N-1-y)*N+x)*4+3]=Math.min(255,255*(f[y*N+x]*.5+m[y*N+x]*.55));
 contactMat.map?.dispose();const t=new T.DataTexture(px,N,N);t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;contactMat.map=t;contactMat.needsUpdate=true;contact.scale.set(w,1,d);contact.position.x=cx;contact.position.z=cz}
/* ---- canli gosterge: karttaki yazilimin aynisi WASM olarak calisir ---- */
const dash=(()=>{const cv=document.createElement('canvas');cv.width=480;cv.height=272;const cx=cv.getContext('2d'),tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;tex.flipY=false;tex.anisotropy=8;tex.minFilter=T.LinearMipmapLinearFilter;let x=null,im,on=false,s=0,v=0,g=0,tl=0;
 const TM=[15,19,24,28,31,34],rpmOf=(k,g)=>k/3.6/(2*Math.PI*.315)*60*3.04*2.857*(63-TM[g-1])/TM[g-1];
 const show=()=>{x.draw();cx.putImageData(im,0,0);tex.needsUpdate=true;dirty=true};
 const start=()=>{const p=x.init();im=new ImageData(new Uint8ClampedArray(x.memory.buffer,p,480*272*4),480,272)};
 const demo=()=>{start();x.step(2500,0,0,20,0,8,.7,5000);x.step(4000,90,6200,88,5,0,.7,5000);show()};
 (async()=>{try{const b=Uint8Array.from(atob($('dashw').textContent.trim()),c=>c.charCodeAt(0));x=(await WebAssembly.instantiate(b,{})).instance.exports;demo()}catch(e){console.warn('gosterge yazilimi calismadi',e);cx.fillStyle='#0a0e0f';cx.fillRect(0,0,480,272);tex.needsUpdate=true}})();
 return{tex,key(k){if(!x)return;on=k;if(k){start();s=v=g=0;tl=0}else demo()},tick(n){if(!on||!x)return;const dt=Math.min(100,n-(tl||n));if(tl&&dt<45)return;tl=n;s+=dt/1000;const c=s%46;let r=0,inp=0;if(s<2.5){inp=8|16;g=0}else if(c<5&&s<46){r=1500+60*Math.sin(s*9);inp=8;g=0}else{const tgt=c<8?20:c<26?112:c<32?90:c<41?0:0;v+=(tgt>v?Math.min(9*dt/1000*(1-v/170),tgt-v):Math.max(-17*dt/1000,tgt-v));g=Math.max(1,g||1);r=rpmOf(v,g);if(r>8600&&g<6)g++;else if(r<3300&&g>1)g--;r=Math.max(1500,rpmOf(v,g));if(v<1){g=0;inp=8;r=1500}if(c>33&&c<41)inp|=2}
  x.step(Math.round(dt/5)*5,v,r,Math.min(90,40+s),g,inp,.7,root.classList.contains('dark')?40:5000);show()}}})();
/* ---- montaj verisi ---- */
let systems=[],parts=[],batches=[],built=false,t=0,sel=null,scope=null,selMeshes=[],wireMeshes=[];
const mtx=new T.Matrix4(),tv=V(),off=V(),bb=new T.Box3(),geos=[];
const texData=JSON.parse($('tex').textContent),tl=new T.TextureLoader();
const tex=k=>{const x=tl.load(texData[k],()=>dirty=true);x.wrapS=x.wrapT=T.RepeatWrapping;x.anisotropy=4;return x};
const DET={Plastic_Black:['grain',14,.18],Rubber:['grain',12,.3],Seat_Vinyl:['grain',9,.55],Alu_Cast:['cast',10,.2],Engine_Dark:['cast',10,.2],Steel_Brushed:['brush',5]};
function build(gl){const rootN=gl.children[0];gl.updateMatrixWorld(true);const Q=rootN.quaternion.clone(),byMat=new Map(),S=V(),P0=V(),R=new T.Quaternion(),gid=new Map();
 const vec=(a,i)=>V(a[i],a[i+1],a[i+2]).applyQuaternion(Q);
 for(const sn of rootN.children){const s={...sn.userData,subs:[],parts:[]};systems.push(s);
  for(const an of sn.children){const a={...an.userData,sys:s,parts:[]};s.subs.push(a);
   for(const pn of an.children){const u=pn.userData,leaf=pn.children,mesh=leaf[0];const p={no:u.no,n:u.n,m:u.m,s:u.s,t:u.t,kg:u.kg,int:u.i,q:leaf.length,sub:a,sys:s,idx:parts.length,inst:[]};parts.push(p);a.parts.push(p);s.parts.push(p);
    const mat=mesh.material;let B=byMat.get(mat);if(!B)byMat.set(mat,B={mat,geos:new Map(),inst:[],nv:0,ni:0});
    mesh.matrixWorld.decompose(P0,R,S);let g=gid.get(mesh.geometry);
    if(!g){const src=mesh.geometry,pa=src.attributes.position,na=src.attributes.normal,uv=src.attributes.uv,n=pa.count,pos=new Float32Array(n*3),nor=new Float32Array(n*3),uu=new Float32Array(n*2),k=DET[mat.name]?.[1]||4;
     for(let i=0;i<n;i++){const x=pa.getX(i)*S.x,y=pa.getY(i)*S.y,z=pa.getZ(i)*S.z;pos.set([x,y,z],i*3);const a=na.getX(i),b=na.getY(i),c=na.getZ(i),l=Math.hypot(a,b,c)||1;nor.set([a/l,b/l,c/l],i*3);uv?uu.set([uv.getX(i),uv.getY(i)],i*2):uu.set([(x+z*.7)*k,(y+z*.7)*k],i*2)}
     g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(nor,3));g.setAttribute('uv',new T.BufferAttribute(uu,2));g.setIndex(new T.BufferAttribute(new Uint32Array(src.index.array),1));g.computeBoundingBox();g.computeBoundingSphere();gid.set(src,g)}
    p.g=g;p.mat=mat;if(!B.geos.has(g)){B.geos.set(g,-1);B.nv+=g.attributes.position.count;B.ni+=g.index.count}
    const a1=vec(u.a,0),b1=vec(u.b,0);leaf.forEach((l,i)=>{l.matrixWorld.decompose(P0,R,S);const m=new T.Matrix4().compose(P0,R,V(1,1,1)),box=g.boundingBox.clone().applyMatrix4(m),o={p,m,box,o:[V(),a1,b1,vec(u.c,u.c.length>3?i*3:0)],cur:V()};p.inst.push(o);B.inst.push(o)})}}}
 for(const B of byMat.values()){if(B.mat.name==='Screen'){B.mat=new T.MeshBasicMaterial({map:dash.tex,toneMapped:false});for(const o of B.inst)o.p.mat=B.mat}const m=B.mat,d=DET[m.name];if(d){if(d[0]==='brush'){m.roughnessMap=tex('brushORM');m.roughness=.85}else{m.normalMap=tex(d[0]+'N');m.normalScale.set(d[2],d[2])}}if(m.map)m.map.anisotropy=8;
  const b=new T.BatchedMesh(B.inst.length,B.nv,B.ni,m);b.sortObjects=false;b.perObjectFrustumCulled=false;b.frustumCulled=false;for(const g of B.geos.keys())B.geos.set(g,b.addGeometry(g));
  B.inst.forEach(o=>{o.id=b.addInstance(B.geos.get(o.p.g));o.b=b;b.setMatrixAt(o.id,o.m)});b.userData.inst=B.inst;b.userData.mat=m;b.castShadow=!m.transparent;b.receiveShadow=true;scene.add(b);batches.push(b)}
 built=true}
const offset=(o,out)=>{const k=Math.min(2,Math.floor(t)),f=t-k;return out.copy(o.o[k]).lerp(o.o[k+1],f)};
const all=[];
function pose(){for(const p of parts)for(const o of p.inst){offset(o,o.cur);mtx.copy(o.m);mtx.elements[12]+=o.cur.x;mtx.elements[13]+=o.cur.y;mtx.elements[14]+=o.cur.z;o.b.setMatrixAt(o.id,mtx)}
 const k=Math.max(0,1-t*6);floorMat.opacity=(root.classList.contains('dark')?.4:.16)*k;contactMat.opacity=k;key.shadow.intensity=k;poseSel();vis();dirty=true}
let visKey='',nk=0;const own=()=>!!(sel&&scope&&scope.o===sel.o); // secili grup tek basina gosteriliyor
function vis(){const k=`${t<.02}|${sel?1:0}|${own()}|${scope?scope.id??=++nk:0}|${wire}`;if(k===visKey)return;visKey=k;const g=sel&&!own(),hide=t<.02&&(!scope||scope.parts.some(p=>!p.int));
 for(const b of batches){b.visible=!foreign&&(g||!wire);b.material=g?ghost:b.userData.mat;b.castShadow=!sel&&!b.userData.mat.transparent}
 for(const p of parts){const on=(!scope||scope.set.has(p))&&!(p.int&&hide);if(on!==p.on){p.on=on;for(const o of p.inst)o.b.setVisibleAt(o.id,on)}}
 for(const m of wireMeshes)m.visible=wire&&!g&&!foreign&&m.userData.p.on;ghost.opacity=t<.02?.10:.16;floor.visible=contact.visible=t<.166&&!scope}
function boxOf(ps,out=new T.Box3()){out.makeEmpty();for(const p of ps)for(const o of p.inst){bb.copy(o.box).translate(o.cur);out.union(bb)}return out}
/* ---- secim ---- */
function clearSel(){for(const m of selMeshes){scene.remove(m);m.dispose()}selMeshes=[]}
const inst=(p,mat)=>{const m=new T.InstancedMesh(p.g,mat,p.inst.length);m.frustumCulled=false;m.userData.p=p;scene.add(m);return m};
function poseSel(){for(const m of wire?selMeshes.concat(wireMeshes):selMeshes){m.userData.p.inst.forEach((o,i)=>{mtx.copy(o.m);mtx.elements[12]+=o.cur.x;mtx.elements[13]+=o.cur.y;mtx.elements[14]+=o.cur.z;m.setMatrixAt(i,mtx)});m.instanceMatrix.needsUpdate=true}}
function drawSel(){clearSel();if(sel&&!own())for(const p of sel.parts){const m=inst(p,hot);m.renderOrder=10;selMeshes.push(m)}poseSel();vis();dirty=true}
function setWire(on){wire=on;if(on&&!wireMeshes.length){const c=new Map();for(const p of parts){let m=c.get(p.mat);if(!m){m=p.mat.clone();m.wireframe=true;c.set(p.mat,m)}wireMeshes.push(inst(p,m))}}poseSel();vis();dirty=true}
function select(o,{focus=true,scroll=true}={}){if(o&&scope&&!o.parts.every(p=>scope.set.has(p)))scope=null;if(!o)scope=null;sel=o;drawSel();card();mark(scroll);layout();if(focus)frame(o?sel.parts:parts)}
/* ---- kamera ---- */
let free={x:0,y:0,w:innerWidth,h:innerHeight},anim=null,fr={c:V(),r:1};
function radius(b){return Math.max(.012,b.getSize(tv).length()/2)}
function distFor(r){const f=camera.fov*Math.PI/360,hh=Math.tan(f)*free.h/innerHeight,hw=Math.tan(f)*free.w/innerHeight;return r/Math.sin(Math.atan(Math.min(hh,hw)))}
const FR={c:V(),d:1},_r=V(),_u=V(),_p=V();
// tum parcalarin izdusumune gore sıkı kadraj
function fit(ps,dir){_r.crossVectors(V(0,1,0),dir).normalize();_u.crossVectors(dir,_r);const tn=Math.tan(camera.fov*Math.PI/360),th=tn*free.h/innerHeight,tw=tn*free.w/innerHeight,P=[];let a=1e9,b=-1e9,c=1e9,d=-1e9,e=1e9,f=-1e9;for(const p of ps)for(const o of p.inst){const h=o.h??=o.box.getSize(V()).multiplyScalar(.5),q=o.q??=o.box.getCenter(V());_p.copy(q).add(o.cur);const x=_p.dot(_r),y=_p.dot(_u),z=_p.dot(dir),ex=Math.abs(h.x*_r.x)+Math.abs(h.y*_r.y)+Math.abs(h.z*_r.z),ey=Math.abs(h.x*_u.x)+Math.abs(h.y*_u.y)+Math.abs(h.z*_u.z);P.push(x,y,z,ex,ey);a=Math.min(a,x-ex);b=Math.max(b,x+ex);c=Math.min(c,y-ey);d=Math.max(d,y+ey);e=Math.min(e,z);f=Math.max(f,z)}
 const X=(a+b)/2,Y=(c+d)/2,Z=(e+f)/2;let D=0;for(let i=0;i<P.length;i+=5)D=Math.max(D,(Math.abs(P[i]-X)+P[i+3]*.92)/tw+P[i+2]-Z,(Math.abs(P[i+1]-Y)+P[i+4]*.92)/th+P[i+2]-Z);FR.c.set(0,0,0).addScaledVector(_r,X).addScaledVector(_u,Y).addScaledVector(dir,Z);FR.d=D*1.03;return FR}
function wholeDist(b,dir){const r=V().crossVectors(V(0,1,0),dir).normalize(),u=V().crossVectors(dir,r),s=b.getSize(V()),tn=Math.tan(camera.fov*Math.PI/360),th=tn*free.h/innerHeight,tw=tn*free.w/innerHeight;let d=0;for(const x of[-.5,.5])for(const y of[-.5,.5])for(const z of[-.5,.5]){const p=V(x*s.x,y*s.y,z*s.z);d=Math.max(d,Math.abs(p.dot(r))/tw+p.dot(dir),Math.abs(p.dot(u))/th+p.dot(dir))}return d}
function flush(){controls.enableDamping=false;const a=controls.autoRotate;controls.autoRotate=false;controls.update();controls.enableDamping=true;controls.autoRotate=a}
function frame(ps,dir,instant){flush();const whole=ps===parts;dir=(dir||camera.position.clone().sub(controls.target)).normalize();const f=fit(ps,dir),c=f.c.clone(),d=whole?f.d:sel?.kind==='p'?Math.max(.22,f.d*(own()?1.25:free.h<260?1.4:1.9)):f.d*1.08;
 anim={t0:performance.now(),ms:instant||matchMedia('(prefers-reduced-motion:reduce)').matches?0:650,a:controls.target.clone(),b:c,da:camera.position.distanceTo(controls.target),db:d,va:camera.position.clone().sub(controls.target).normalize(),vb:dir,base:c.clone()};if(!anim.ms)stepAnim(1e12);dirty=true}
function stepAnim(now){const k=anim.ms?Math.min(1,(now-anim.t0)/anim.ms):1,e=k<.5?4*k*k*k:1-(-2*k+2)**3/2;controls.target.lerpVectors(anim.a,anim.b,e);const v=anim.va.clone().lerp(anim.vb,e).normalize();camera.position.copy(controls.target).addScaledVector(v,Math.exp(Math.log(anim.da)*(1-e)+Math.log(anim.db)*e));dirty=true;if(k>=1)anim=null}
const HOME=V(1,.36,.52).normalize();
$('reset').onclick=()=>{if(foreign)return homeForeign();if(sel)select(null,{focus:false});frame(parts,HOME.clone())};
function layout(){const w=innerWidth,h=innerHeight,m=w<760,open=!$('bom').hidden,top=$('card').hidden?64:$('card').getBoundingClientRect().bottom+6;let x=0,y=top,W=w,bot=$('dock').getBoundingClientRect().top;if(!foreign&&open){if(m)bot=Math.min(bot,$('bom').getBoundingClientRect().top);else W=w-$('bom').offsetWidth}if(!m){y=64;if(!$('card').hidden&&W>760){x=344;W-=344}}
 free={x,y,w:W,h:Math.max(120,bot-y-4)};camera.setViewOffset(w,h,w/2-(x+W/2),h/2-(y+free.h/2),w,h);dirty=true}
function resize(){renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(innerWidth,innerHeight,false);camera.aspect=innerWidth/innerHeight;layout();camera.updateProjectionMatrix();dirty=true}
let rw=innerWidth;addEventListener('resize',()=>{resize();if(built&&!foreign&&rw!==innerWidth){rw=innerWidth;frame(sel?sel.parts:parts,null,true)}});
/* ---- patlatma ---- */
const range=$('lvl');let tAnim=null,last=3;
function setT(v,follow=true){const ps=sel?sel.parts:parts,fo=follow&&!anim,dir=camera.position.clone().sub(controls.target),dn=dir.clone().normalize();let c0,d0=1;if(fo){const f=fit(ps,dn);c0=f.c.clone();d0=f.d}t=Math.max(0,Math.min(3,v));pose();
 if(fo){const f=fit(ps,dn),k=sel?.kind==='p'?1:f.d/d0;controls.target.sub(c0).multiplyScalar(k).add(f.c);camera.position.copy(controls.target).addScaledVector(dir,k)}
 range.value=t;range.style.setProperty('--p',t/3*100+'%');const st=Math.round(t);document.querySelectorAll('#stops button').forEach((b,i)=>b.setAttribute('aria-pressed',Math.abs(t-i)<.02));$('boom').textContent=t>.01?'Topla':'Patlat';$('boom').setAttribute('aria-pressed',t>.01);range.setAttribute('aria-valuetext',['Montaj','Sistem','Alt grup','Parça'][st])}
function goT(v){const ms=matchMedia('(prefers-reduced-motion:reduce)').matches?0:500+450*Math.abs(v-t);tAnim={a:t,b:v,t0:performance.now(),ms};if(v>0)last=v;if(!ms){setT(v);tAnim=null}}
range.oninput=()=>{tAnim=null;setT(+range.value);if(t>.05)last=t};
$('boom').onclick=()=>goT(t>.01?0:last);
document.querySelectorAll('#stops button').forEach((b,i)=>b.onclick=()=>goT(i));
/* ---- BOM ---- */
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),low=s=>s.toLocaleLowerCase('tr-TR'),list=$('list');
const sum=ps=>ps.reduce((a,p)=>a+p.kg*p.q,0),cnt=ps=>ps.reduce((a,p)=>a+p.q,0);
function renderBom(){list.innerHTML=systems.map((s,i)=>`<section data-s="${i}"><div class="h s"><button class="tg" aria-expanded="false" aria-label="${esc(s.n)} grubunu aç"></button><button class="nm" data-g="s${i}"><span>${esc(s.n)}</span><small>${s.parts.length} kalem</small></button></div><div class="k" hidden>${s.subs.map((a,j)=>`<div class="sub" data-a="${i}.${j}"><div class="h a"><button class="tg" aria-expanded="false" aria-label="${esc(a.n)} grubunu aç"></button><button class="nm" data-g="a${i}.${j}"><span>${esc(a.n)}</span><small>${a.parts.length}</small></button></div><div class="k" hidden>${a.parts.map(p=>`<button class="r" data-p="${p.idx}"><span class="no">${p.no}</span><span class="tx">${esc(p.n)}<small>${esc(p.s)}</small></span><span class="q">${p.q}</span></button>`).join('')}</div></div>`).join('')}</div></section>`).join('');
 parts.forEach(p=>{p.txt=low([p.no,p.n,p.m,p.s,p.t,p.sub.n,p.sys.n].join(' '))});rows=[...list.querySelectorAll('.r')];$('tot').textContent=`${nf(parts.length)} kalem, ${nf(cnt(parts))} adet`}
let rows=[];
const setOpen=(h,on)=>{h.nextElementSibling.hidden=!on;h.firstElementChild.setAttribute('aria-expanded',on)};
function shown(){return parts.filter(p=>!p.out)}
function filter(){const w=low($('q').value).split(/\s+/).filter(Boolean),f=$('sup').value,on=w.length||f;let n=0;parts.forEach((p,i)=>{p.out=!((!f||p.t===f)&&w.every(x=>p.txt.includes(x)));rows[i].hidden=p.out;n+=!p.out});
 list.querySelectorAll('.sub').forEach(e=>{const [i,j]=e.dataset.a.split('.'),v=systems[i].subs[j].parts.some(p=>!p.out);e.hidden=!v;setOpen(e.firstElementChild,!!on&&v)});list.querySelectorAll('section').forEach(e=>{const v=systems[e.dataset.s].parts.some(p=>!p.out);e.hidden=!v;setOpen(e.firstElementChild,!!on&&v)});
 $('none').hidden=n>0;const s=shown();$('tot').textContent=`${nf(s.length)} kalem, ${nf(cnt(s))} adet`;if(!on&&sel)mark(true)}
$('q').oninput=filter;$('sup').onchange=filter;
const grp=o=>({kind:'g',o,parts:o.parts}),one=p=>({kind:'p',o:p,parts:[p]});
list.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.classList.contains('tg'))return setOpen(b.parentElement,b.getAttribute('aria-expanded')!=='true');
 if(b.dataset.p)return select(one(parts[+b.dataset.p]),{scroll:false});const g=b.dataset.g,[i,j]=g.slice(1).split('.');setOpen(b.parentElement,true);select(grp(g[0]==='s'?systems[i]:systems[i].subs[j]),{scroll:false})};
function mark(scroll){list.querySelectorAll('[aria-current]').forEach(e=>e.removeAttribute('aria-current'));if(!sel)return;let el;if(sel.kind==='p'){el=rows[sel.o.idx];if(scroll){setOpen(el.closest('section').firstElementChild,true);setOpen(el.closest('.sub').firstElementChild,true)}}else{const si=systems.indexOf(sel.o.sys||sel.o);el=list.querySelector(`[data-g="${sel.o.sys?`a${si}.${sel.o.sys.subs.indexOf(sel.o)}`:`s${si}`}"]`);if(scroll)setOpen(el.closest('section').firstElementChild,true)}
 el.setAttribute('aria-current','true');if(scroll&&!$('bom').hidden){const r=el.getBoundingClientRect(),l=list.getBoundingClientRect();list.scrollTop+=r.top-l.top-l.height/2+r.height/2}}
function card(){const c=$('card');c.hidden=!sel;if(!sel)return;const o=sel.o,p=sel.kind==='p';$('cn').textContent=o.n;$('cp').textContent=p?`${o.no} · ${o.sys.n} › ${o.sub.n}`:(o.sys?`${o.no} · ${o.sys.n}`:`${o.no} · Sistem`);
 $('cd').innerHTML=(p?[['Adet',nf(o.q)],['Malzeme',o.m],['Ölçü',o.s],['Tedarik',o.t],['Kütle',(o.q>1?'adedi ':'')+'≈ '+kgT(o.kg)]]:[['Kalem',nf(o.parts.length)],['Adet',nf(cnt(o.parts))],['Kütle','≈ '+kgT(sum(o.parts))]]).map(([k,v])=>`<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join('');$('iso').setAttribute('aria-pressed',own());$('off').textContent=scope&&!own()?'Geri':'Kapat';$('prev').hidden=$('next').hidden=!p}
function back(){scope&&!own()?select({kind:scope.kind,o:scope.o,parts:scope.parts}):select(null)}
const step=d=>{if(sel?.kind!=='p')return;const s0=shown().length&&!sel.o.out?shown():parts,s=scope&&scope.parts.length>1?s0.filter(p=>scope.set.has(p)):s0,i=s.indexOf(sel.o);select(one(s[(i+d+s.length)%s.length]))};
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);$('off').onclick=back;
$('iso').onclick=()=>{scope=own()?null:{...sel,set:new Set(sel.parts)};drawSel();card();layout();frame(sel.parts)};
addEventListener('keydown',e=>{if(!built||foreign)return;const inp=/INPUT|SELECT/.test(e.target.tagName);if(e.key==='Escape'){if(!$('menu').hidden)menu(false);else if(sel)back()}else if(!inp&&sel?.kind==='p'&&(e.key==='ArrowDown'||e.key==='ArrowUp')){e.preventDefault();step(e.key==='ArrowDown'?1:-1)}});
function panel(on){$('bom').hidden=!on;root.classList.toggle('bom',on);$('listb').setAttribute('aria-pressed',on);layout();if(on&&sel)mark(true);frame(sel?sel.parts:parts)}
$('listb').onclick=()=>panel($('bom').hidden);$('bx').onclick=()=>panel(false);
$('csv').onclick=()=>{const q=s=>`"${String(s).replace(/"/g,'""')}"`,L=[['Poz','Sistem','Alt grup','Parça','Adet','Malzeme','Ölçü','Tedarik','Birim kütle (kg, tahmini)','Toplam kütle (kg, tahmini)'],...shown().map(p=>[p.no,p.sys.n,p.sub.n,p.n,p.q,p.m,p.s,p.t,String(p.kg).replace('.',','),String(+(p.kg*p.q).toPrecision(4)).replace('.',',')])];
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+L.map(r=>r.map(q).join(';')).join('\r\n')],{type:'text/csv;charset=utf-8'}));a.download='dual_sport_250_bom.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4e3)};
/* ---- modelden secme ---- */
const ray=new T.Raycaster();let pd=null;
$('c').addEventListener('pointerdown',e=>{pd=e.isPrimary?[e.clientX,e.clientY,performance.now()]:null;anim=null;menu(false)});
$('c').addEventListener('pointerup',e=>{if(!pd||!built||foreign||Math.hypot(e.clientX-pd[0],e.clientY-pd[1])>7||performance.now()-pd[2]>600)return;ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);let best=null;
 for(const b of batches){const h=[];b.raycast(ray,h);for(const x of h)if(!best||x.distance<best.distance)best={distance:x.distance,p:b.userData.inst[x.batchId].p}}
 if(!best)return sel&&!scope&&select(null,{focus:false});if(sel?.o===best.p)return;select(one(best.p))});
$('c').addEventListener('wheel',()=>anim=null,{passive:true});
/* ---- gorunum ---- */
const mats=f=>foreign?foreign.traverse(o=>{if(o.isMesh)[].concat(o.material).forEach(f)}):batches.forEach(b=>f(b.userData.mat));
const toggle=(id,f)=>{const b=$(id);b.onclick=()=>{const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f(on);dirty=true}};
toggle('key',on=>{dash.key(on);menu(false)});$('eye').onclick=()=>{if(sel)select(null,{focus:false});menu(false);if(t>.01)setT(0,false);flush();const p=parts.find(p=>p.mat.map===dash.tex),c=boxOf([p]).getCenter(V()),n=V(0,.69,-.72).normalize();const dir=n.clone().multiplyScalar(.36);anim={t0:performance.now(),ms:matchMedia('(prefers-reduced-motion:reduce)').matches?0:900,a:controls.target.clone(),b:c,da:camera.position.distanceTo(controls.target),db:Math.max(.36,.2*1.0/Math.min(1,camera.aspect)*1.05),va:camera.position.clone().sub(controls.target).normalize(),vb:n,base:c.clone()};if(!anim.ms)stepAnim(1e12)};
toggle('spin',on=>controls.autoRotate=on);toggle('wire',on=>{setWire(on);if(foreign)mats(m=>m.wireframe=on)});toggle('dark',on=>{root.classList.toggle('dark',on);scene.background.set(on?BG.dark:BG.light);if(built)pose();if(foreign)floorMat.opacity=on?.4:.16});
function menu(on){$('menu').hidden=!on;$('viewb').setAttribute('aria-expanded',on)}$('viewb').onclick=()=>menu($('menu').hidden);
/* ---- dis GLB ---- */
const gltf=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),parse=buf=>new Promise((r,j)=>gltf.parse(buf,'',g=>r(g.scene),j)),paint=()=>new Promise(r=>setTimeout(r,40));
function lights(){const L=size.length();key.position.set(L*.55,L*1.25,L*.5);rim.position.set(-L*.8,L*.7,-L*.7);const s=key.shadow.camera;s.left=s.bottom=-L*.75;s.right=s.top=L*.75;s.near=L*.2;s.far=L*3;s.updateProjectionMatrix();floor.scale.set(L*6,1,L*6);renderer.shadowMap.needsUpdate=true}
const triMesh=r=>cb=>{const a=V(),b=V(),c=V();r.traverse(o=>{if(!o.isMesh)return;const p=o.geometry.attributes.position,ix=o.geometry.index,n=ix?ix.count:p.count,at=i=>ix?ix.getX(i):i;for(let i=0;i+2<n;i+=3){a.fromBufferAttribute(p,at(i)).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(p,at(i+1)).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(p,at(i+2)).applyMatrix4(o.matrixWorld);cb(a,b,c)}})};
function homeForeign(){flush();const b=new T.Box3().setFromObject(foreign,true),c=b.getCenter(V());const d=wholeDist(b,HOME)*1.05;controls.target.copy(c);camera.position.copy(c).addScaledVector(HOME,d);dirty=true}
async function openFile(f){if(!f)return;menu(false);loaderEl.classList.remove('err');loaderEl.hidden=false;msg.textContent='Dosya açılıyor';await paint();
 try{const r=await parse(await f.arrayBuffer());if(sel)select(null,{focus:false});if(foreign)scene.remove(foreign);foreign=r;scene.add(r);visKey='';vis();r.updateMatrixWorld(true);let b=new T.Box3().setFromObject(r,true);const c=b.getCenter(V());r.position.x-=c.x;r.position.z-=c.z;r.position.y-=b.min.y;r.updateMatrixWorld(true);b=new T.Box3().setFromObject(r,true);b.getSize(size);r.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;[].concat(o.material).forEach(m=>m.wireframe=wire)}});
  key.shadow.intensity=1;contactMat.opacity=1;floor.visible=contact.visible=true;contactMat.opacity=1;floorMat.opacity=root.classList.contains('dark')?.4:.16;lights();bakeContact(triMesh(r),b);panel(false);anim=null;root.classList.add('foreign');layout();homeForeign();$('name').textContent=f.name;loaderEl.hidden=true}
 catch(e){console.error(e);fail(/DRACO/i.test(e?.message)?'Bu dosya Draco ile sıkıştırılmış. Sıkıştırmasız .glb olarak dışa aktarıp tekrar dene.':'Dosya açılamadı. Tek parça, geçerli bir .glb seç.')}}
$('open').onclick=()=>$('file').click();$('file').onchange=e=>{openFile(e.target.files[0]);e.target.value=''};
$('back').onclick=()=>{scene.remove(foreign);foreign=null;root.classList.remove('foreign');$('name').textContent='Dual-Sport 250';t=0;boxOf(parts).getSize(size);visKey='';setT(0,false);boxOf(parts).getSize(size);lights();bakeContact(contactTris,boxOf(parts));layout();frame(parts,HOME.clone(),true)};
addEventListener('dragover',e=>e.preventDefault());addEventListener('drop',e=>{e.preventDefault();openFile(e.dataTransfer.files[0])});
loaderEl.onclick=()=>{if(loaderEl.classList.contains('err')&&built)loaderEl.hidden=true};
const contactTris=cb=>{const a=V(),b=V(),c=V();for(const p of parts){if(p.int)continue;const g=p.g,q=g.attributes.position,ix=g.index.array;for(const o of p.inst){if(o.box.min.y>size.y*.42)continue;for(let i=0;i<ix.length;i+=3){a.fromBufferAttribute(q,ix[i]).applyMatrix4(o.m);b.fromBufferAttribute(q,ix[i+1]).applyMatrix4(o.m);c.fromBufferAttribute(q,ix[i+2]).applyMatrix4(o.m);cb(a,b,c)}}}};
let lt=0;(function loop(n){requestAnimationFrame(loop);const dt=Math.min(.1,(n-lt)/1000||0);lt=n;
 if(tAnim){const k=Math.min(1,(n-tAnim.t0)/tAnim.ms),e=k<.5?2*k*k:1-(-2*k+2)**2/2;setT(tAnim.a+(tAnim.b-tAnim.a)*Math.max(0,e));if(k>=1){tAnim=null}}
 dash.tick(n);if(anim)stepAnim(n);controls.minDistance=.03;controls.maxDistance=60;controls.zoomToCursor=true;if(controls.update(dt)||anim||controls.autoRotate)dirty=true;
 if(dirty){dirty=false;const d=camera.position.distanceTo(controls.target);camera.near=Math.max(.004,Math.min(.2,d*.04));camera.far=d+Math.max(30,size.length()*8);camera.updateProjectionMatrix();renderer.render(scene,camera)}})(0);
(async()=>{resize();await paint();try{const s=atob($('glb').textContent.trim()),b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);$('glb').remove();const g=await parse(b.buffer);build(g);
 pose();const bx=boxOf(parts);bx.getSize(size);lights();bakeContact(contactTris,bx);renderBom();setT(0,false);resize();frame(parts,HOME.clone(),true);renderer.render(scene,camera);loaderEl.hidden=true;
 window.__viewer={camera,controls,scene,renderer,T,parts,systems,batches,setT,select,one,grp,frame,get t(){return t},get sel(){return sel},boxOf,get free(){return free},poke:()=>dirty=true}}catch(e){console.error(e);fail('Model yüklenemedi. Sayfayı yenile veya başka bir tarayıcı dene.')}})();
