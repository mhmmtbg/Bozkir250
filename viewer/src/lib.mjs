import * as T from 'three';
import {mergeGeometries,toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export {T};
{const B=T.BufferGeometry.prototype,am=B.applyMatrix4,cl=B.clone;B.applyMatrix4=function(m){am.call(this,m);if(this.cad)this.cad.M=m.clone().multiply(this.cad.M);else this.preM=m.clone().multiply(this.preM||new T.Matrix4());return this};
B.clone=function(){const g=cl.call(this);if(this.cad)g.cad={...this.cad,M:this.cad.M.clone()};else{g.src=this.src||this;g.preM=this.preM&&this.preM.clone()}return g};}
export const tag=(g,c)=>{g.cad={M:new T.Matrix4(),...c};return g};const A3=q=>[q.x,q.y,q.z];
export const V=(x,y,z=0)=>new T.Vector3(x,y,z);
const v3=a=>a.isVector3?a.clone():V(...a);
export const lerp=(a,b,t)=>a+(b-a)*t;
export function mesh(pos,idx){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);return g;}
export function curve(pts,n){const c=new T.CatmullRomCurve3(pts.map(v3),false,'centripetal');return Array.from({length:n+1},(_,i)=>c.getPoint(i/n));}
// loft closed loops; CCW orientation fixed automatically through signed volume
export function loft(secs,caps=true){return tag(loft0(secs,caps),{op:'loft',secs:secs.map(s=>s.map(A3)),caps})}
function loft0(secs,caps=true){const n=secs[0].length,p=[],ix=[];
 secs.forEach(s=>s.forEach(q=>p.push(q.x,q.y,q.z)));
 for(let i=0;i<secs.length-1;i++)for(let j=0;j<n;j++){const k=(j+1)%n,a=i*n+j,b=i*n+k,c=a+n,d=b+n;ix.push(a,b,d,a,d,c);}
 if(caps)for(const [i,f] of [[0,1],[secs.length-1,0]]){const c=V(0,0,0);secs[i].forEach(q=>c.add(q));c.divideScalar(n);const ci=p.length/3;p.push(c.x,c.y,c.z);
  for(let j=0;j<n;j++){const a=i*n+j,b=i*n+(j+1)%n;f?ix.push(ci,b,a):ix.push(ci,a,b);}}
 return orient(mesh(p,ix));}
export function orient(g){const p=g.attributes.position,ix=g.index.array;let v=0;const a=V(0,0),b=V(0,0),c=V(0,0);
 for(let i=0;i<ix.length;i+=3){a.fromBufferAttribute(p,ix[i]);b.fromBufferAttribute(p,ix[i+1]);c.fromBufferAttribute(p,ix[i+2]);v+=a.dot(b.cross(c));}
 if(v<0)for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t;}return g;}
export function tube(pts,r,seg=24,rad=8,smooth=true){const g=tube0(pts,r,seg,rad,smooth);const P=(smooth?curve(pts,seg):pts.map(v3));return tag(g,{op:'tube',ctrl:pts.map(v3).map(A3),pts:P.map(A3),smooth,r:typeof r==='function'?P.map((_,i)=>r(i/(P.length-1))):r})}
function tube0(pts,r,seg=24,rad=8,smooth=true){const P=smooth?curve(pts,seg):pts.map(v3);const rf=typeof r==='function'?r:()=>r;
 const c=new T.CatmullRomCurve3(P);const fr=[];let n=null;
 return loft(P.map((p,i)=>{const t=(P[Math.min(i+1,P.length-1)].clone().sub(P[Math.max(i-1,0)])).normalize();
  if(!n){n=Math.abs(t.z)<.9?V(0,0,1):V(0,1,0);}n=n.clone().sub(t.clone().multiplyScalar(n.dot(t))).normalize();const b=t.clone().cross(n);const R=rf(i/(P.length-1));
  return Array.from({length:rad},(_,k)=>{const a=k/rad*Math.PI*2;return p.clone().addScaledVector(n,Math.cos(a)*R).addScaledVector(b,Math.sin(a)*R)})}));}
// lathe: profile [[r,h]...] about axis dir from p
export function turned(p,dir,prof,seg=24){return tag(turned0(p,dir,prof,seg),{op:'rev',p:A3(v3(p)),dir:A3(v3(dir).normalize()),prof:prof.map(q=>[Math.max(q[0],0),q[1]]),seg})}
function turned0(p,dir,prof,seg=24){const g=new T.LatheGeometry(prof.map(q=>new T.Vector2(Math.max(q[0],0),q[1])),seg);
 g.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0,1,0),v3(dir).normalize()));g.translate(...v3(p).toArray());g.deleteAttribute('uv');g.deleteAttribute('normal');
 return fixOut(g,p,dir);}
function fixOut(g){return orient(g);}
export function cyl(a,b,r,seg=16,ch=.002,r2=r){a=v3(a);b=v3(b);const L=a.distanceTo(b);ch=Math.min(ch,r*.5,L*.4);return turned(a,b.clone().sub(a),[[0,0],[r-ch,0],[r,ch],[r2,L-ch],[r2-ch,L],[0,L]],seg);}
export function bolt(p,dir,r=.006,h=.005){return turned(p,dir,[[0,0],[r,0],[r,h*.8],[r*.85,h],[0,h]],6);}
export function plate(pts,z0,z1,bev=.002,holes=[],cs=5){return tag(plate0(pts,z0,z1,bev,holes,cs),{op:'ext',pts:pts.map(q=>[...q]),rt:pts.rt,z0,z1,bev,holes:holes.map(h=>h.length===3&&typeof h[0]==='number'?{c:h}:h.cc?{c:h.cc}:{pts:h.map(q=>[...q]),rt:h.rt})})}
function plate0(pts,z0,z1,bev=.002,holes=[],cs=5){{let a=0;for(let i=0;i<pts.length;i++){const p=pts[i],q=pts[(i+1)%pts.length];a+=p[0]*q[1]-q[0]*p[1]}if(a<0)pts=pts.slice().reverse()}const s=new T.Shape(pts.map(q=>new T.Vector2(q[0],q[1])));
 holes.forEach(h=>{const q=new T.Path();if(h.length===3)q.absarc(h[0],h[1],h[2],0,Math.PI*2,true);else q.setFromPoints(h.map(e=>new T.Vector2(e[0],e[1])));s.holes.push(q)});
 const g=new T.ExtrudeGeometry(s,{depth:z1-z0-2*bev,bevelEnabled:bev>0,bevelThickness:bev,bevelSize:bev,bevelOffset:-bev,bevelSegments:1,curveSegments:cs});g.translate(0,0,z0+bev);g.deleteAttribute('uv');g.deleteAttribute('normal');return g;}
// rounded polygon outline
export function round(pts,r,n=3){const o=[];const N=pts.length;for(let i=0;i<N;i++){const p=new T.Vector2(...pts[i]),a=new T.Vector2(...pts[(i+N-1)%N]),b=new T.Vector2(...pts[(i+1)%N]);
 const da=a.clone().sub(p),db=b.clone().sub(p);const k=Math.min(r,da.length()*.45,db.length()*.45);const A=p.clone().add(da.setLength(k)),B=p.clone().add(db.setLength(k));
 for(let j=0;j<=n;j++){const t=j/n;o.push([(1-t)**2*A.x+2*t*(1-t)*p.x+t*t*B.x,(1-t)**2*A.y+2*t*(1-t)*p.y+t*t*B.y]);}}o.rt={pts:pts.map(q=>[...q]),r};return o;}
export function circ(x,y,r,n=20){const o=Array.from({length:n},(_,i)=>[x+Math.cos(i/n*2*Math.PI)*r,y+Math.sin(i/n*2*Math.PI)*r]);if(n>=8)o.cc=[x,y,r];return o;}
export function box(c,s,b=.003,rot=[0,0,0]){const g=plate(round([[-s[0]/2,-s[1]/2],[s[0]/2,-s[1]/2],[s[0]/2,s[1]/2],[-s[0]/2,s[1]/2]],Math.min(b*2,s[0]*.4,s[1]*.4),2),-s[2]/2,s[2]/2,Math.min(b,s[2]*.3,s[0]*.3,s[1]*.3));
 g.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(...rot)));g.translate(...c);return g;}
const sp=(a,e)=>Math.sign(a)*Math.abs(a)**e;
// interpolate table of stations with catmull-rom per parameter
export function stations(tab,n){const m=tab.length-1,o=[];for(let i=0;i<=n;i++){const t=i/n*m,k=Math.min(Math.floor(t),m-1),f=t-k;
 o.push(tab[0].map((_,q)=>{const a=tab[Math.max(k-1,0)][q],b=tab[k][q],c=tab[k+1][q],d=tab[Math.min(k+2,m)][q];return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f*f*f)}));}return o;}
// body [x,yBottom,yTop,halfW,exponent,topNarrow]
export function body(tab,n=20,m=24){return loft(stations(tab,n).map(([x,b,t,w,e,k=0])=>Array.from({length:m},(_,i)=>{const a=i/m*2*Math.PI,s=sp(Math.sin(a),2/e);const y=(b+t)/2+(t-b)/2*s;return V(x,y,w*(1-k*(s*.5+.5))*sp(Math.cos(a),2/e))})));}
// fender [x,y,halfW,drop,crease]
export function fender(tab,th=.004,n=24,m=12){const S=stations(tab,n);return loft(S.map((s,i)=>{const a=S[Math.max(i-1,0)],b=S[Math.min(i+1,n)];const t=V(b[0]-a[0],b[1]-a[1]).normalize();const nn=V(-t.y,t.x);if(nn.y<0)nn.negate();
 const f=(o)=>Array.from({length:m+1},(_,j)=>{const u=j/m*2-1;const h=-s[3]*Math.abs(u)**3.2+(s[4]||0)*(1-Math.min(1,Math.abs(u)*2.4))+o;return V(s[0]+nn.x*h,s[1]+nn.y*h,(s[2]-(o<0?th*.7:0))*u)});
 return [...f(0),...f(-th).reverse()]}));}
// side panel between two curves; z=f(x,y,u,v)
export function panel(top,bot,zf,th=.004,nu=20,nv=7,roll=.008){const A=curve(top.map(p=>[p[0],p[1],0]),nu),B=curve(bot.map(p=>[p[0],p[1],0]),nu);
 return loft(A.map((a,i)=>{const b=B[i],u=i/nu;const F=(inn)=>Array.from({length:nv+1},(_,j)=>{let v=j/nv;v=.5-.5*Math.cos(v*Math.PI);v=lerp(j/nv,v,.6);const x=lerp(a.x,b.x,v),y=lerp(a.y,b.y,v);
  const e=Math.min(v,1-v)*a.distanceTo(b),eu=Math.min(u,1-u)*.5;const q=Math.max(0,1-Math.min(e,eu)/.012);return V(x,y,zf(x,y,u,v)-roll*q*q-inn)});
  return [...F(0),...F(th).reverse()]}));}
export function mirror(g){const h=mirror0(g);if(!h.cad&&!h.preM)h.preM=new T.Matrix4().makeScale(1,1,-1);return h}
function mirror0(g){const h=g.clone();h.scale(1,1,-1);if(h.index){const a=h.index.array;for(let i=0;i<a.length;i+=3){const t=a[i];a[i]=a[i+1];a[i+1]=t;}return h;}
 const p=h.attributes.position.array;for(let i=0;i<p.length;i+=9)for(let k=0;k<3;k++){const t=p[i+k];p[i+k]=p[i+3+k];p[i+3+k]=t;}return h;}
export function finish(gs,mat,crease=.6){let g=mergeGeometries(gs.map(q=>{let h=q.index?q.toNonIndexed():q.clone();for(const k of Object.keys(h.attributes))if(k!=='position')h.deleteAttribute(k);
  // remove degenerate triangles
  const p=h.attributes.position.array,o=[];const a=V(0,0),b=V(0,0),c=V(0,0);for(let i=0;i<p.length;i+=9){a.fromArray(p,i);b.fromArray(p,i+3);c.fromArray(p,i+6);if(b.clone().sub(a).cross(c.clone().sub(a)).length()>1e-10)o.push(...p.slice(i,i+9));}
  const r=new T.BufferGeometry();r.setAttribute('position',new T.Float32BufferAttribute(o,3));return toCreasedNormals(r,crease)}));
 const p=g.attributes.position,n=g.attributes.normal,uv=new Float32Array(p.count*2);
 for(let i=0;i<p.count;i+=3){let nx=0,ny=0,nz=0;for(let k=0;k<3;k++){nx+=n.getX(i+k);ny+=n.getY(i+k);nz+=n.getZ(i+k);}
  for(let k=0;k<3;k++){const j=i+k,x=p.getX(j),y=p.getY(j),z=p.getZ(j);let u,v;
   if(mat.planar){const U=(x+1.1)/2.3,W=(1.35-y)/1.15*.5;if(nz>=0){u=U;v=W}else{u=1-U;v=W+.5}}
   else{const s=mat.scale||8,ax=Math.abs(nx),ay=Math.abs(ny),az=Math.abs(nz);[u,v]=az>=ax&&az>=ay?[x,y]:ay>=ax?[x,z]:[z,y];u*=s;v*=s;}
   uv[j*2]=u;uv[j*2+1]=v;}}
 g.setAttribute('uv',new T.BufferAttribute(uv,2));return g;}
