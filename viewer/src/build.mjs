import {T,V,parts,systems,explode,mass,BM,finish,mirror} from './core.mjs';
import engine from './p_engine.mjs';import {frame,front,rear} from './p_chassis.mjs';import {exhaust,fuel,cooling,bodywork,electric} from './p_body.mjs';
import {textures} from './tex.mjs';import {Document,NodeIO,Logger} from '@gltf-transform/core';import {weld,quantize,prune,simplify} from '@gltf-transform/functions';import {MeshoptSimplifier} from 'meshoptimizer';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import fs from 'fs';
export const M={Body_Graphic:{c:'#ffffff',m:0,r:.34,map:1},Body_Petrol:{c:'#11666d',m:0,r:.34},Body_Bone:{c:'#e9e6dc',m:0,r:.34},Plastic_Black:{c:'#1f2224',m:0,r:.72},Seat_Vinyl:{c:'#23272a',m:0,r:.72},Rubber:{c:'#18191a',m:0,r:.9},Frame_Paint:{c:'#2b3033',m:.3,r:.42},Alu_Cast:{c:'#a9adb0',m:.95,r:.5},Engine_Dark:{c:'#50555a',m:.85,r:.5},Steel_Brushed:{c:'#c9cbcc',m:1,r:.36},Chrome:{c:'#e2e4e6',m:1,r:.12},Exhaust_Steel:{c:'#b9aa98',m:1,r:.32},Rim_Black:{c:'#26292b',m:.7,r:.35},Spoke:{c:'#c4c7c9',m:1,r:.28},Chain_Steel:{c:'#8d8672',m:1,r:.38},Fork_Amber:{c:'#c58a2e',m:1,r:.3},Radiator_Core:{c:'#474c50',m:.6,r:.5},Lens_Clear:{c:'#dfe9ee',m:0,r:.05,a:.3},Light_LED:{c:'#ffffff',m:0,r:.3,e:'#fff4dc'},Lens_Red:{c:'#a01414',m:0,r:.2,e:'#3a0202'},Lens_Amber:{c:'#e07a10',m:0,r:.25,e:'#301600'},Mirror_Glass:{c:'#f2f5f7',m:1,r:.03},Screen:{c:'#0a1114',m:0,r:.08,e:'#0b2b30'},Brake_Fluid_Cap:{c:'#33373a',m:.4,r:.4},Plate_White:{c:'#f4f4f0',m:0,r:.5},Bolt_Zinc:{c:'#d2cfc0',m:1,r:.34},Gear_Steel:{c:'#9fa6ab',m:1,r:.3},Copper:{c:'#b5743f',m:1,r:.35},Gasket:{c:'#3d6b4a',m:0,r:.8},Friction:{c:'#6b4a35',m:.1,r:.85}};
frame();engine();exhaust();fuel();cooling();front();rear();bodywork();electric();
// numaralar
systems.forEach((s,i)=>{s.no=String((i+1)*100);let n=(i+1)*1000;s.subs.forEach((a,j)=>{a.no=`${(i+1)*100+(j+1)}`;a.parts.forEach((p,k)=>{p.no=`${a.no}-${String(k+1).padStart(2,'0')}`;p.q=p.at.length})})});
explode();
const doc=new Document().setLogger(new Logger(Logger.Verbosity.ERROR)),buf=doc.createBuffer(),sc=doc.createScene('Scene');const lin=h=>{const c=new T.Color(h);return[c.r,c.g,c.b]};
const tx=await textures(),mats={};for(const [k,m] of Object.entries(M)){const q=mats[k]=doc.createMaterial(k).setBaseColorFactor([...lin(m.c),m.a??1]).setMetallicFactor(m.m).setRoughnessFactor(m.r);if(m.a)q.setAlphaMode('BLEND');if(m.e)q.setEmissiveFactor(lin(m.e));if(m.map)q.setBaseColorTexture(doc.createTexture('graphic').setImage(tx.graphic).setMimeType('image/webp'))}
fs.writeFileSync('tex.json',JSON.stringify(Object.fromEntries(['grainN','castN','brushORM'].map(k=>[k,'data:image/webp;base64,'+tx[k].toString('base64')]))));
const root=doc.createNode('Dual_Sport_250').setRotation([0,-Math.SQRT1_2,0,Math.SQRT1_2]).setExtras({bom:1,kind:'root'});sc.addChild(root);
const mc={},r4=x=>Math.round(x*1e4)/1e4,r3=v=>[r4(v.x),r4(v.y),r4(v.z)];let tU=0,tR=0,tot=0,q=new T.Quaternion(),t=V(0,0),s3=V(0,0);const rep=[];
for(const s of systems){const sn=doc.createNode(s.name).setExtras({kind:'sys',no:s.no,n:s.name});root.addChild(sn);let sk=0;
 for(const a of s.subs){const an=doc.createNode(a.name).setExtras({kind:'sub',no:a.no,n:a.name});sn.addChild(an);
  for(const p of a.parts){const key=p.key?p.key+p.mat:null;let e=key&&mc[key];
   if(!e){const g=finish(p.g,{planar:p.mat==='Body_Graphic'},p.mat==='Seat_Vinyl'?1:.6);g.computeBoundingBox();const c=g.boundingBox.getCenter(V(0,0));g.translate(-c.x,-c.y,-c.z);
    for(const v of g.attributes.position.array)if(!isFinite(v))throw p.name;
    const ac=(n,ty)=>doc.createAccessor().setType(ty).setArray(new Float32Array(g.attributes[n].array)).setBuffer(buf),pr=doc.createPrimitive().setMaterial(mats[p.mat]).setAttribute('POSITION',ac('position','VEC3')).setAttribute('NORMAL',ac('normal','VEC3'));if(p.mat==='Body_Graphic')pr.setAttribute('TEXCOORD_0',ac('uv','VEC2'));
    e={mesh:doc.createMesh(p.name).addPrimitive(pr),c,n:g.attributes.position.count/3};if(key)mc[key]=e;tU+=e.n}
   tR+=e.n*p.at.length;const kg=mass(p);tot+=kg*p.q;sk+=kg*p.q;rep.push([kg*p.q,p.no,p.name,e.n*p.q]);
   const same=p.o.every(o=>o[2].distanceTo(p.o[0][2])<1e-5);
   const pn=doc.createNode(`${p.no} ${p.name}`).setExtras({kind:'part',no:p.no,n:p.name,m:BM[p.m][0],s:p.s,t:p.t,kg:+kg.toPrecision(3),i:p.int?1:0,a:r3(p.o[0][0]),b:r3(p.o[0][1]),c:(same?[p.o[0]]:p.o).flatMap(o=>r3(o[2]))});an.addChild(pn);
   p.at.forEach((m,i)=>{const mm=m.clone().multiply(new T.Matrix4().makeTranslation(e.c.x,e.c.y,e.c.z));mm.decompose(t,q,s3);pn.addChild(doc.createNode(`${p.no}.${i+1}`).setMesh(e.mesh).setTranslation(t.toArray()).setRotation(q.toArray()))});}}
 console.log(s.no,s.name,sk.toFixed(1),'kg');}
console.log('BOM satir',parts.length,'adet',parts.reduce((a,p)=>a+p.q,0),'benzersiz ucgen',tU,'cizilen',tR,'kutle',tot.toFixed(1));
rep.sort((a,b)=>b[0]-a[0]);console.log(rep.slice(0,22).map(r=>r[0].toFixed(2)+' '+r[2]).join(' | '));console.log(rep.sort((a,b)=>b[3]-a[3]).slice(0,14).map(r=>r[3]+' '+r[2]).join(' | '));
await doc.transform(weld(),simplify({simplifier:MeshoptSimplifier,ratio:.6,error:.0009}),prune({keepLeaves:true,keepExtras:true}),quantize({quantizePosition:14,quantizeNormal:8,quantizeTexcoord:14}));
const out=await new NodeIO().registerExtensions(ALL_EXTENSIONS).writeBinary(doc);fs.writeFileSync('model.glb',out);console.log('GLB',(out.length/1e6).toFixed(2));
