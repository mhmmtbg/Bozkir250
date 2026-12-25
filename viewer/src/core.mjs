import {T,V,mirror,finish,turned,cyl,plate,tube,circ,round,loft} from './lib.mjs';
export * from './lib.mjs';
export const PI=Math.PI;
export const v3=a=>a.isVector3?a.clone():V(...a);
/* ---------- malzemeler: BOM metni + yogunluk ---------- */
export const BM={ALD:['Al döküm AlSi9Cu3',2750],A60:['Alüminyum 6061-T6',2700],A75:['Alüminyum 7075-T6',2810],CRM:['Çelik 25CrMo4',7850],C42:['Çelik 42CrMo4',7850],C16:['Sementasyon çeliği 16MnCr5',7850],C100:['Rulman çeliği 100Cr6',7810],S235:['Çelik S235',7850],S355:['Çelik S355',7850],SPR:['Yay çeliği 54SiCr6',7850],X5:['Paslanmaz X5CrNi18-10',7900],X45:['Supap çeliği X45CrSi9-3',7700],X30:['Paslanmaz X30Cr13',7750],GG:['Dökme demir GJL-250',7200],B88:['Çelik 8.8, çinko kaplı',7850],B109:['Çelik 10.9, çinko kaplı',7850],
PP:['Polipropilen PP',910],ABS:['ABS',1050],PA:['PA66-GF30',1360],PC:['Polikarbonat PC',1200],NBR:['NBR kauçuk',1200],EPDM:['EPDM kauçuk',1150],NR:['Doğal kauçuk karışımı',1150],FKM:['FKM (Viton)',1850],PU:['PU köpük',60],PTFE:['PTFE kaplı bronz',7500],CU:['Bakır',8900],CUZ:['Pirinç CuZn39Pb3',8500],GRA:['Grafit/çelik conta',3000],MLS:['Çok katlı çelik conta',7600],PAP:['Selülozik conta',1100],FR:['Sinter balata',5200],MAG:['NdFeB mıknatıs + çelik',7600],GLS:['Cam, ayna kaplı',2500],ROC:['Cam elyafı',150],ELK:['Elektrik montajı',2500],PE:['HDPE',950],TI:['Al-Si dövme piston alaşımı',2700],ZN:['Zamak ZP5',6700]};
export const parts=[],systems=[];let sys,sub;
export const S=(name,d,k=0)=>{sys={name,d,k,subs:[]};systems.push(sys)};
export const A=(name,d,o={})=>{sub={name,d,k:o.k??sys.subs.length,int:o.int?1:0,parts:[]};sys.subs.push(sub)};
export const DZ=z=>sub.parts.forEach(p=>p.at=p.at.map(m=>new T.Matrix4().makeTranslation(0,0,z).multiply(m)));
export const Tm=(x,y,z)=>new T.Matrix4().makeTranslation(x,y,z);
export const onDir=(p,dir)=>new T.Matrix4().compose(v3(p),new T.Quaternion().setFromUnitVectors(V(0,1,0),v3(dir).normalize()),V(1,1,1));
const D={x:[1,0,0],y:[0,1,0],z:[0,0,1]};
export const dir=d=>d==null?null:typeof d==='string'?V(...D[d[0]]).multiplyScalar(d[1]==='-'?-1:1):v3(d).normalize();
// o: d yon(ler), at ornek matrisleri, m malzeme, s olcu, t tedarik, w et kalinligi, kg, k katman
export function P(name,mat,g,o={}){const p={name,mat,g:Array.isArray(g)?g.flat():[g],at:o.at||[new T.Matrix4()],d:o.d,k:o.k??sub.parts.length,m:o.m||'S235',s:o.s||'',t:o.t||'İmalat',w:o.w,kg:o.kg,key:o.key,cut:o.cut,int:o.int??sub.int,sys,sub};
 p.dirs=p.at.map((_,i)=>dir(typeof o.d==='function'?o.d(i):Array.isArray(o.d)&&(typeof o.d[0]!=='number')?o.d[i]:o.d));sub.parts.push(p);parts.push(p);return p;}
const flip=d=>typeof d==='string'?(d[0]==='z'?'z'+(d[1]==='-'?'+':'-'):d):d?[d[0],d[1],-d[2]]:d;
export function LR(name,mat,g,o={}){g=Array.isArray(g)?g.flat():[g];const k=o.k??sub.parts.length;P(name+' (sağ)',mat,g,{...o,k});P(name+' (sol)',mat,g.map(mirror),{...o,k,d:flip(o.d)});}
/* ---------- standart elemanlar ---------- */
export const ring=(p,d,ri,ro,w,seg=24,c=.0006)=>{c=Math.min(c,(ro-ri)*.3,w*.3);return turned(p,d,[[ri,c],[ri+c,0],[ro-c,0],[ro,c],[ro,w-c],[ro-c,w],[ri+c,w],[ri,w-c],[ri,c]],seg)};
export const O=[0,0,0],Z=[0,0,1],Zn=[0,0,-1],Y=[0,1,0];
const boltG=(d,L,soc)=>{const r=d/2;return soc?[turned(O,Y,[[0,-L],[r*.8,-L],[r,-L+r*.3],[r,0],[r*1.55,0],[r*1.55,d*.9],[r*1.4,d],[r*.75,d],[r*.75,d*.5],[0,d*.5]],12)]
 :[turned(O,Y,[[0,-L],[r*.8,-L],[r,-L+r*.3],[r,0],[r*2.1,0],[r*2.1,d*.16],[r*1.2,d*.3],[0,d*.3]],12),turned([0,d*.25,0],Y,[[0,0],[r*1.62,0],[r*1.62,d*.5],[r*1.4,d*.6],[0,d*.6]],6)]};
const cache={};
export function BOLT(spec,list,o={}){const [,d,L]=spec.match(/M([\d.]+)×(\d+)/).map(Number),soc=o.soc;const key='b'+spec+(soc?'s':'');
 P(o.n||(soc?'İmbus cıvata':'Flanşlı cıvata'),o.mat||'Bolt_Zinc',cache[key]??=boltG(d/1000,L/1000,soc),{m:d>=10?'B109':'B88',s:spec+(soc?' ISO 4762':' EN 1665'),t:'Standart',key,...o,at:list.map(([p,q])=>onDir(p,q)),d:o.d||list.map(([,q])=>q)});}
export function NUT(sz,list,o={}){const d=sz/1000,key='n'+sz;P(o.n||'Flanşlı somun','Bolt_Zinc',cache[key]??=[turned(O,Y,[[d*.5,0],[d*1.05,0],[d*1.05,d*.15],[d*.85,d*.3],[d*.5,d*.3],[d*.5,0]],12),turned([0,d*.28,0],Y,[[d*.5,0],[d*.9,0],[d*.9,d*.5],[d*.78,d*.62],[d*.5,d*.62],[d*.5,0]],6)],{m:'B88',s:`M${sz} EN 1661`,t:'Standart',key,...o,at:list.map(([p,q])=>onDir(p,q)),d:o.d||list.map(([,q])=>q)});}
export function BRG(code,ri,ro,w,list,o={}){const key='r'+code;const rm=(ri+ro)/2,h=(ro-ri)*.3;cache[key]??=(()=>{const b=[ring([0,-w/2,0],Y,ro-h,ro,w,24),ring([0,-w/2,0],Y,ri,ri+h,w,24)];const n=8;for(let i=0;i<n;i++){const a=i/n*2*PI;b.push(new T.IcosahedronGeometry((ro-ri)*.27,1).deleteAttribute('uv').deleteAttribute('normal').translate(Math.cos(a)*rm,0,Math.sin(a)*rm));}return b})();
 P(o.n||'Bilyalı rulman','Gear_Steel',cache[key],{m:'C100',s:`${code}, ${(ri*2e3).toFixed(0)}×${(ro*2e3).toFixed(0)}×${(w*1e3).toFixed(0)} mm`,t:'Standart',key,...o,at:list.map(([p,q])=>onDir(p,q)),d:o.d||list.map(([,q])=>q)});}
export function SEAL(ri,ro,w,list,o={}){const f=x=>(x*2e3).toFixed(0),key=`s${f(ri)}-${f(ro)}-${f(w)}`;P(o.n||'Yağ keçesi','Rubber',cache[key]??=[ring([0,-w/2,0],Y,ri,ro,w,24)],{m:'NBR',s:`${f(ri)}×${f(ro)}×${(w*1e3).toFixed(0)} mm`,t:'Standart',key,...o,at:list.map(([p,q])=>onDir(p,q)),d:o.d||list.map(([,q])=>q)});}
export function CLAMPS(r,list,o={}){const key='c'+r;P(o.n||'Hortum kelepçesi','Steel_Brushed',cache[key]??=[ring([0,-.004,0],Y,r,r+.0012,.008,20,.0002),...[plate([[-.004,r],[.004,r],[.004,r+.008],[-.004,r+.008]],-.0045,.0045,.0005)]],{m:'X5',s:`Ø${(r*2e3).toFixed(0)} mm`,t:'Standart',key,...o,at:list.map(([p,q])=>onDir(p,q)),d:o.d||list.map(()=>'y+')});}
export const spring=(a,b,R,r,n,rad=6,per=11)=>{a=v3(a);b=v3(b);const d=b.clone().sub(a),L=d.length();d.normalize();const p=Math.abs(d.z)<.9?V(0,0,1):V(1,0,0);p.addScaledVector(d,-p.dot(d)).normalize();const q=d.clone().cross(p);const N=Math.round(n*per);return tube(Array.from({length:N+1},(_,i)=>{const t=i/N,g=t*n*2*PI;return a.clone().addScaledVector(d,r+t*(L-2*r)).addScaledVector(p,Math.cos(g)*R).addScaledVector(q,Math.sin(g)*R)}),r,1,rad,false)};
export function gear(c,r,N,z0,z1,bore,holes=[]){const m=2*r/N,o=[];for(let i=0;i<N;i++)for(const [f,k] of[[0,-1.15],[.24,-1.15],[.40,.95],[.60,.95],[.76,-1.15]].slice(1).concat()){const a=(i+f)/N*2*PI,q=r+k*m;o.push([c.x+Math.cos(a)*q,c.y+Math.sin(a)*q])}return plate(o,z0,z1,0,[...(bore?[circ(c.x,c.y,bore,16)]:[]),...holes]);}
export function inset(p,d){const n=p.length;let a=0;for(let i=0;i<n;i++){const q=p[(i+1)%n];a+=p[i][0]*q[1]-q[0]*p[i][1]}const s=a>0?1:-1;return p.map((c,i)=>{const A=p[(i+n-1)%n],B=p[(i+1)%n];const l1=Math.hypot(c[0]-A[0],c[1]-A[1])||1,l2=Math.hypot(B[0]-c[0],B[1]-c[1])||1;let x=-(c[1]-A[1])/l1-(B[1]-c[1])/l2,y=(c[0]-A[0])/l1+(B[0]-c[0])/l2;const l=Math.hypot(x,y)||1;return[c[0]+x/l*d*s,c[1]+y/l*d*s]})}
export function dish(o,z0,z1,w,holes=[],bev=.004){const s=Math.sign(z1-z0),zi=z1-s*w,h=[Math.min(z0,zi),Math.max(z0,zi)];return[plate(o,h[0],h[1],0,[inset(o,w)]),plate(o,Math.min(zi,z1),Math.max(zi,z1),Math.min(bev,w*.45),holes)]}
export const rect=(x0,y0,x1,y1,r=0)=>r?round([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],r,3):[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];
export const arcs=(c,r0,r1,a0,a1,n=12)=>{const o=[];for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;o.push([c.x+Math.cos(a)*r1,c.y+Math.sin(a)*r1])}for(let i=n;i>=0;i--){const a=a0+(a1-a0)*i/n;o.push([c.x+Math.cos(a)*r0,c.y+Math.sin(a)*r0])}return o};
export function hull(p){p=p.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const c=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);const h=q=>{const s=[];for(const x of q){while(s.length>1&&c(s.at(-2),s.at(-1),x)<=0)s.pop();s.push(x)}s.pop();return s};return[...h(p),...h(p.reverse())]}
/* ---------- patlatma yerlesimi ---------- */
const sweep=(b,o,d,g)=>{let t0=-1e9,t1=1e9;for(const a of['x','y','z']){const lo=o.min[a]-g-b.max[a],hi=o.max[a]+g-b.min[a];if(Math.abs(d[a])<1e-6){if(lo>=0||hi<=0)return null}else{const p=lo/d[a],q=hi/d[a];t0=Math.max(t0,Math.min(p,q));t1=Math.min(t1,Math.max(p,q))}}return t1>t0?[t0,t1]:null};
function layout(it,gap,tmin,grow){ // it: {box,d,k,own}
 const pl=[];it.forEach(e=>{e.off=V(0,0,0);if(!e.d)pl.push({box:e.box,d:null})});
 const G=new Map();it.filter(e=>e.d).forEach(e=>{const q=[e.own,e.k,...e.d.toArray().map(x=>x.toFixed(2))].join();(G.get(q)||G.set(q,[]).get(q)).push(e)});
 for(const g of[...G.values()].sort((a,b)=>a[0].k-b[0].k)){const d=g[0].d;let t=tmin;const ext=Math.max(...g.map(e=>{const s=e.box.getSize(V(0,0));return Math.abs(s.x*d.x)+Math.abs(s.y*d.y)+Math.abs(s.z*d.z)}));const gp=gap+ext*grow;
  const bl=pl.filter(p=>p.own===undefined||p.own!==g[0].own);
  for(const e of g)for(const p of bl)if(!p.d||p.d.dot(d)>.9){const s=sweep(e.box,p.box,d,gp);if(s&&s[1]>t)t=s[1]}
  for(let n=0;n<60;n++){let hit=false;for(const e of g)for(const p of bl){const s=sweep(e.box,p.box,d,gp*.5);if(s&&s[0]<t&&s[1]>t+1e-6){t=s[1]+1e-5;hit=true}}if(!hit)break}
  for(const e of g){e.off=d.clone().multiplyScalar(t);pl.push({box:e.box.clone().translate(e.off),d,own:e.own})}}}
const uni=bs=>bs.reduce((a,b)=>a.union(b),new T.Box3());
export function explode(){const pt=V(0,0);
 for(const p of parts){const ps=[];for(const g of p.g){const a=g.attributes.position;for(let i=0;i<a.count;i++)ps.push(V(a.getX(i),a.getY(i),a.getZ(i)))}p.boxes=p.at.map(m=>{const b=new T.Box3();for(const q of ps)b.expandByPoint(pt.copy(q).applyMatrix4(m));return b});}
 const it=(p)=>p.boxes.map((box,i)=>({p,i,box,d:p.dirs[i],k:p.k,own:p}));
 const D=s=>dir(s.d);
 // asama 1
 for(const s of systems)for(const a of s.subs){a.items=a.parts.flatMap(it);a.box=uni(a.items.map(e=>e.box))}
 const lay=(bx,arr,g,t,gr)=>{const l=arr.map((s,i)=>({box:bx(s),d:D(s),k:s.k,own:i}));layout(l,g,t,gr);return l.map(e=>e.off)};
 const s1=lay(s=>uni(s.subs.map(a=>a.box)),systems,.07,.1,.05);
 systems.forEach(s=>{s.a2=lay(a=>a.box,s.subs,.03,.05,.08);s.b2=uni(s.subs.map((a,i)=>a.box.clone().translate(s.a2[i])))});const s2=lay(s=>s.b2,systems,.09,.1,.04);
 systems.forEach(s=>{s.subs.forEach(a=>{layout(a.items,.008,.02,.18);a.b3=uni(a.items.map(e=>e.box.clone().translate(e.off)))});s.a3=lay(a=>a.b3,s.subs,.04,.05,.04);s.b3=uni(s.subs.map((a,i)=>a.b3.clone().translate(s.a3[i])))});const s3=lay(s=>s.b3,systems,.12,.1,.02);
 const lift=[0,0,0],all=[[],[],[]];
 systems.forEach((s,si)=>s.subs.forEach((a,ai)=>a.items.forEach(e=>{const o=[s1[si].clone(),s2[si].clone().add(s.a2[ai]),s3[si].clone().add(s.a3[ai]).add(e.off)];(e.p.o??=[])[e.i]=o;o.forEach((q,j)=>all[j].push(e.box.clone().translate(q)))})));
 all.forEach((b,j)=>{const u=uni(b);lift[j]=Math.max(0,-u.min.y);const z=u.getSize(V(0,0));console.log('stage',j+1,z.toArray().map(x=>x.toFixed(2)).join(' × '),'lift',lift[j].toFixed(2))});
 parts.forEach(p=>p.o.forEach(o=>o.forEach((q,j)=>q.y+=lift[j])));
}
export function mass(p){if(p.kg!=null)return p.kg;let vol=0,ar=0;const a=V(0,0),b=V(0,0),c=V(0,0);for(const g0 of p.g){const g=g0.index?g0.toNonIndexed():g0,q=g.attributes.position;let v=0;for(let i=0;i<q.count;i+=3){a.fromBufferAttribute(q,i);b.fromBufferAttribute(q,i+1);c.fromBufferAttribute(q,i+2);const x=b.clone().sub(a).cross(c.clone().sub(a));ar+=x.length()/2;v+=a.dot(b.clone().cross(c))/6}vol+=Math.abs(v)}return(p.w?ar*p.w:vol)*BM[p.m][1];}
