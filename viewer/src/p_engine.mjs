import {DZ,T,V,PI,S,A,P,LR,BOLT,NUT,BRG,SEAL,CLAMPS,Tm,onDir,ring,spring,gear,inset,dish,rect,arcs,hull,turned,cyl,plate,round,circ,box,body,tube,loft,O,Z,Zn,Y,v3} from './core.mjs';
export const C=V(.075,.365),MA=V(-.02,.40),CO=V(-.083,.395),BA=V(.155,.352);
export const u=V(.16,1).normalize(),v=V(u.y,-u.x);
export const E=(h,x=0,z=0)=>{const p=C.clone().addScaledVector(u,h).addScaledVector(v,x);p.z=z;return p};
const M4=h=>new T.Matrix4().makeRotationZ(-Math.atan2(u.x,u.y)).setPosition(E(h));
const slab=(h0,h1,o,holes=[],b=.002)=>{const f=q=>{const o=q.map(p=>[p[0],-p[1]]);if(q.rt)o.rt={pts:q.rt.pts.map(p=>[p[0],-p[1]]),r:q.rt.r};if(q.cc)o.cc=[q.cc[0],-q.cc[1],q.cc[2]];return o};return plate(f(o),0,h1-h0,b,holes.map(f)).rotateX(-PI/2).applyMatrix4(M4(h0))}; // outline (x,z)
const at=(c,z)=>V(c.x,c.y,z);
const U=[u.x,u.y,0],Un=[-u.x,-u.y,0];
export default function(){
S('Motor','y-');
/* karter dis hatti */
const path=round([[.150,.4405],[.214,.395],[.212,.30],[.14,.256],[.02,.250],[-.105,.268],[-.140,.37],[-.118,.458],[.030,.4605]],.022,3);
const cs=path;
const wall=(()=>{const i0=cs.findIndex(p=>p[0]>.17),n=cs.length;const L=[];L.push([.136,.4435]);for(let k=0;k<n;k++){const p=cs[(i0+k)%n];if(p[1]>.43&&p[0]>.02&&p[0]<.16)continue;L.push(p)}L.push([.0425,.4585]);const c=[.05,.355];const I=L.slice(1,-1).map((p,i)=>{const a=L[i],b=L[i+2];let x=-(b[1]-a[1]),y=b[0]-a[0];const l=Math.hypot(x,y);x/=l;y/=l;if((c[0]-p[0])*x+(c[1]-p[1])*y<0){x=-x;y=-y}return[p[0]+x*.006,p[1]+y*.006]});I.unshift([.136,.4375]);I.push([.0425,.4525]);return[...L,...I.reverse()]})();
const bores=[[C.x,C.y,.031],[MA.x,MA.y,.0235],[CO.x,CO.y,.0235],[BA.x,BA.y,.0175],[-.02,.335,.015]];
const halfDeck=s=>{const o=[[-.062,0],[-.0445,0]];for(let i=0;i<=10;i++){const a=PI-i/10*PI;o.push([Math.cos(a)*.0445,Math.sin(a)*.0445*s])}o.push([.062,0],[.062,.056*s],[-.062,.056*s]);return slab(.080,.088,o,[],.0005)};
// CAD icin kapali cidar + silindir yuvasi kesimi; goruntuleyicide acik cidar
const cadWall=(z0,z1)=>{const g=plate(wall,z0,z1,0);g.cad=plate(cs,z0,z1,0,[inset(cs,.006)]).cad;return g},spigot=()=>[cyl(E(.060),E(.100),.0445,28,.0001)];
const lbp=[[-.005,.4995],[.005,.309],[.075,.296],[.138,.315],[.128,.424],[-.026,.365]];
const spb=[[-.060,.446],[-.126,.395],[-.060,.350]],pb=[[.045,.3205],[.0182,.2823],[.0718,.2823]];
const bp=[[-.086,.465],[-.1085,.362],[-.093,.326],[-.03,.269],[.045,.2605],[.125,.273],[.200,.316],[.186,.398],[.125,.430],[.038,.467]];
const js=[[-.128,.42],[-.128,.335],[-.075,.272],[-.02,.262],[.08,.262],[.183,.291],[.205,.36],[.176,.425],[-.05,.450],[-.104,.446]];
const st=[[-.047,-.046],[.047,-.046],[-.047,.046],[.047,.046]];
const half=s=>[cadWall(s>0?0:-.050,s>0?.050:0),plate(cs.map(p=>p),s>0?.050:-.056,s>0?.056:-.050,.0015,bores),halfDeck(s),...[[C,.031,.038],[MA,.0235,.029],[CO,.0235,.029],[BA,.0175,.022]].map(([c,a,b])=>ring(at(c,s>0?.036:-.0506),Z,a,b,.0151,24)),
 ...js.map(([x,y])=>cyl([x,y,s>0?0:-.053],[x,y,s>0?.053:0],.008,10,.0002)),...st.map(([x,z])=>[x,z]).filter(([x,z])=>z*s>0).map(([x,z])=>cyl(E(.050,x,z),E(.0865,x,z),.0088,12,.0002)),...(s>0?bp.map(([x,y])=>cyl([x,y,.030],[x,y,.0558],.0085,10,.0002)).concat(pb.map(([x,y])=>cyl([x,y,.036],[x,y,.0555],.0068,10,.0002))):[...spb.map(([x,y])=>cyl([x,y,-.0924],[x,y,-.052],.0062,10,.0002)),...lbp.slice(1).map(([x,y])=>cyl([x,y,-.0555],[x,y,-.0400],.0080,10,.0002)),plate(hull([...circ(-.005,.4995,.0085,16),...circ(.036,.450,.010,16)]),-.0560,-.0410,.0004)]),
 box([-.118,.468,s*.03],[.03,.03,.022],.003),box([.2,.262,s*.045],[.026,.03,.02],.003),plate(hull([...circ(.200,.262,.013,16),...circ(.183,.291,.011,16),...circ(.160,.282,.010,16)]),s>0?.030:-.0555,s>0?.0555:-.030,.0006),...(s>0?[]:[[-.019,.466,-.015],[-.072,.462,-.075]].map(([x,y,a])=>plate(hull([...circ(x,y,.009,16),...circ(a,.447,.010,16)]),-.0475,-.036,.0005)))];
A('Krank ve piston',null,{int:1});
{const t=.62,R=.0268,L=.100,pin=E(R*Math.cos(t),R*Math.sin(t)),hp=R*Math.cos(t)+Math.sqrt(L*L-(R*Math.sin(t))**2),pp=E(hp);const px=pin.clone().sub(C).normalize(),ang=Math.atan2(px.y,px.x);
 const web=arcs(C,0,.056,ang+PI*.42,ang+PI*1.58,20).slice(0,21);const wo=[...web];for(let i=0;i<=8;i++){const a=ang-.9+i/8*1.8;wo.push([pin.x+Math.cos(a)*.020,pin.y+Math.sin(a)*.020])}
 P('Krank kolu, sağ','Gear_Steel',[plate(wo,.0105,.027,.0015,[circ(pin.x,pin.y,.0145,16)]),turned(at(C,.027),Z,[[0,0],[.0175,0],[.0175,.004],[.0125,.004],[.0125,.032],[.010,.033],[.010,.052],[0,.052]],20)],{d:'z+',m:'C42',s:'Strok 53,6 mm, muylu Ø25'});
 P('Krank kolu, sol','Gear_Steel',[plate(wo,-.027,-.0105,.0015,[circ(pin.x,pin.y,.0145,16)]),turned(at(C,-.027),Zn,[[0,0],[.0175,0],[.0175,.004],[.0125,.004],[.0125,.0302],[.0085,.0306],[.0085,.055],[.0068,.068],[.006,.068],[.006,.08],[0,.08]],20)],{d:'z-',m:'C42',s:'Strok 53,6 mm, konik uç 1:5',k:0});
 P('Krank pimi','Chrome',cyl(at(pin,-.027),at(pin,.027),.0145,20,.001),{d:'z+',k:3,m:'C16',s:'Ø29×54 mm'});
 const rd=pp.clone().sub(pin).normalize(),rn=V(rd.y,-rd.x),Rm=new T.Matrix4().makeBasis(rn,rd,V(0,0,1)).setPosition(pin);
 const beam=[[-.013,.018],[.013,.018],[.0075,.0898],[-.0075,.0898]];
 P('Biyel kolu','Steel_Brushed',[ring([0,0,-.009],Z,.0185,.0245,.018,28),ring([0,.1,-.009],Z,.0095,.0135,.018,24),plate(beam,-.003,.003,.001),plate([[-.0145,.018],[-.010,.018],[-.0050,.0910],[-.0088,.0910]],-.007,.007,.001),plate([[.010,.018],[.0145,.018],[.0088,.0910],[.0050,.0910]],-.007,.007,.001)].map(g=>g.applyMatrix4(Rm)),{d:null,m:'C42',s:'Merkezler arası 100 mm'});
 P('Biyel büyük göz rulmanı','Gear_Steel',[ring(at(pin,-.0085),Z,.0148,.0158,.017,20,.0002),...Array.from({length:14},(_,i)=>{const a=i/14*2*PI;return cyl([pin.x+Math.cos(a)*.0165,pin.y+Math.sin(a)*.0165,-.0075],[pin.x+Math.cos(a)*.0165,pin.y+Math.sin(a)*.0165,.0075],.0017,6,.0002)})],{d:'z-',m:'C100',s:'İğneli kafes K29×37×17',t:'Standart'});
 const pr=[[0,.0205],[.034,.0205],[.0382,.0195],[.0382,.017],[.0355,.017],[.0355,.0155],[.0382,.0155],[.0382,.0125],[.0355,.0125],[.0355,.011],[.0382,.011],[.0382,.008],[.0355,.008],[.0355,.0055],[.0382,.0055],[.0382,-.018],[.0353,-.018],[.0350,-.003],[.0318,.003],[.0308,.0095],[.0250,.0143],[0,.0147]];
 P('Piston','Alu_Cast',[turned(pp,U,pr,36),ring(at(pp,.0098),Z,.0085,.0140,.0246,20),ring(at(pp,-.0344),Z,.0085,.0140,.0246,20)],{d:U,m:'TI',s:'Ø77 mm, sıkıştırma 11:1'});
 P('Yağ segmanı','Chrome',ring(pp.clone().addScaledVector(u,.0056),U,.0357,.0385,.0022,36,.0002),{d:U,m:'GG',s:'77×2,0 mm, 3 parçalı',t:'Satın alma'});
 P('Kompresyon segmanı, 2.','Gear_Steel',ring(pp.clone().addScaledVector(u,.0111),U,.0357,.0385,.0012,36,.0002),{d:U,m:'GG',s:'77×1,0 mm',t:'Satın alma'});
 P('Kompresyon segmanı, 1.','Chrome',ring(pp.clone().addScaledVector(u,.0156),U,.0357,.0385,.0012,36,.0002),{d:U,m:'GG',s:'77×1,0 mm, krom kaplı',t:'Satın alma'});
 P('Piston pimi','Chrome',ring(at(pp,-.0265),Z,.0055,.0085,.053,20),{d:'z+',m:'C16',s:'Ø17×53 mm'});
 P('Pim emniyet segmanı','Steel_Brushed',ring(O,Y,.0075,.0085,.001,16,.0001),{at:[onDir(at(pp,.0275),Z),onDir(at(pp,-.0275),Zn)],d:['z+','z-'],m:'SPR',s:'Ø17×1 mm',t:'Standart'});
 BRG('6305',.0125,.031,.014,[[at(C,.0435),Z],[at(C,-.0435),Zn]],{n:'Krank ana rulmanı'});
 P('Balans mili','Gear_Steel',[cyl(at(BA,-.052),at(BA,.080),.0075,14),plate(arcs(BA,0,.026,PI*.95,PI*2.05,14).slice(0,16),-.034,.034,.001)],{d:'x+',k:20,m:'C42',s:'1:1 karşı dönüşlü'});
 BRG('6202',.0075,.0175,.011,[[at(BA,.044),Z],[at(BA,-.044),Zn]],{n:'Balans mili rulmanı',d:[[.5,0,1],[.5,0,-1]],k:21});
 P('Balans dişlisi, krank','Gear_Steel',gear(C,.0405,36,.0575,.0625,.0125),{d:'z+',k:22,m:'C16',s:'Z36, m2,25'});
 P('Balans dişlisi, mil','Gear_Steel',gear(BA,.0405,36,.0575,.0625,.0075),{d:[.5,0,1],k:23,m:'C16',s:'Z36, m2,25'});
 P('Birincil tahrik dişlisi','Gear_Steel',gear(C,.0251,25,.0635,.0745,.0125),{d:'z+',k:24,m:'C16',s:'Z25, m2'});
 NUT(16,[[at(C,.0752),Z]],{n:'Krank somunu, sağ',k:25});}
A('Şanzıman','x-',{int:1});
{const tm=[15,19,24,28,31,34],ZW=[[-.0363,.015],[-.0203,.0075],[-.0086,.009],[.0046,.008],[.0168,.0075],[.0253,.011]],z=i=>ZW[i][0],w=i=>ZW[i][1];const ord=[0,4,2,3,5,1];
 P('Giriş mili (prizdirek)','Gear_Steel',[cyl(at(MA,-.052),at(MA,.108),.0105,16),cyl(at(MA,.057),at(MA,.098),.012,16)],{d:null,m:'C16',s:'Ø24, frezeli'});
 P('Çıkış mili (grup)','Gear_Steel',[cyl(at(CO,-.086),at(CO,.052),.0115,16)],{d:'y-',m:'C16',s:'Ø23, kamalı uç',k:1});
 ord.forEach((g,i)=>{const n=tm[g];P(`${g+1}. vites dişlisi, giriş`,'Gear_Steel',[gear(MA,n*.001,n,z(i),z(i)+w(i),.0105)],{d:'z+',k:2+i*.01-(i<3?0:0),m:'C16',s:`Z${n}, m2, b ${(w(i)*1e3).toString().replace('.',',')}`});});
 ord.forEach((g,i)=>{const n=63-tm[g];const hl=n>36?Array.from({length:5},(_,j)=>circ(CO.x+Math.cos(j*1.2566)*.026,CO.y+Math.sin(j*1.2566)*.026,.006,8)):[];P(`${g+1}. vites dişlisi, çıkış`,'Gear_Steel',gear(CO,n*.001,n,z(i),z(i)+w(i),.0115,hl),{d:[0,-1,0],k:3+i*.01,m:'C16',s:`Z${n}, m2, b ${(w(i)*1e3).toString().replace('.',',')}, oran ${(n/tm[g]).toFixed(2).replace('.',',')}`});});
 BRG('6204',.010,.0235,.014,[[at(MA,.0435),Z],[at(MA,-.0435),Zn],[at(CO,.0435),Z],[at(CO,-.0435),Zn]],{n:'Şanzıman mili rulmanı',k:8});
 P('Dişli yan pulu','Steel_Brushed',ring(O,Y,.0115,.017,.001,20,.0002),{at:[onDir(at(MA,.0365),Z),onDir(at(MA,-.0365),Zn),onDir(at(CO,.0365),Z),onDir(at(CO,-.0365),Zn)],d:['z+','z-','z+','z-'],k:7,m:'SPR',s:'Ø23×34×1 mm',t:'Standart'});
 SEAL(.0115,.0235,.007,[[at(CO,-.0545),Zn]],{n:'Çıkış mili keçesi',k:9});}
A('Vites seçme','x-',{int:1});
{const dr=V(-.02,.335),f1=V(-.062,.332),f2=V(.006,.348);
 P('Vites tamburu','Steel_Brushed',[turned(at(dr,-.045),Z,[[0,0],[.012,0],[.012,.006],[.019,.006],[.019,.020],[.0165,.021],[.0165,.025],[.019,.026],[.019,.042],[.0165,.043],[.0165,.047],[.019,.048],[.019,.064],[.0165,.065],[.0165,.069],[.019,.070],[.019,.084],[.012,.084],[.012,.090],[0,.090]],24)],{d:null,m:'C42',s:'3 kanallı, Ø38'});
 for(const [i,[c,to,z]] of[[f1,CO,-.0107],[f1,CO,.0147],[f2,MA,.0025]].entries()){const d=to.clone().sub(c).normalize(),a=Math.atan2(d.y,d.x),rr=.0135;const cc=to;P(`Vites çatalı, ${['5-3','4-6','orta'][i]}`,'Alu_Cast',[ring(at(c,z-.008),Z,.005,.009,.016,14),plate(arcs(cc,rr,rr+.006,a+PI-1.25,a+PI+1.25,14),z-.0018,z+.0018,.0004),plate([[c.x-d.y*.005+d.x*.006,c.y+d.x*.005+d.y*.006],[c.x+d.y*.005+d.x*.006,c.y-d.x*.005+d.y*.006],[to.x-d.x*(rr+.002)+d.y*.008,to.y-d.y*(rr+.002)-d.x*.008],[to.x-d.x*(rr+.002)-d.y*.008,to.y-d.y*(rr+.002)+d.x*.008]],z-.0018,z+.0018,.0004)],{d:i==2?'x+':'x-',m:'C42',s:'Sertleştirilmiş uç',k:1+i});}
 P('Çatal mili','Chrome',cyl([0,0,-.05],[0,0,.05],.005,12),{at:[Tm(f1.x,f1.y,0),Tm(f2.x,f2.y,0)],d:['x-','x+'],k:6,m:'C16',s:'Ø10×100 mm'});
 P('Vites mili','Gear_Steel',[cyl([-.085,.305,-.128],[-.085,.305,.0605],.007,12),plate([[-.092,.312],[-.078,.300],[-.03,.322],[-.034,.334]],.057,.060,.0005)],{d:'y-',k:7,m:'C42',s:'Ø14, tırtıllı uç'});
 P('Tambur yıldızı','Gear_Steel',plate(Array.from({length:24},(_,i)=>{const a=i/24*2*PI,r=.013+(i%4<2?.003:0);return[dr.x+Math.cos(a)*r,dr.y+Math.sin(a)*r]}),.0565,.0605,.0004),{d:'z+',k:8,m:'C16',s:'6 kademe + boş'});
 P('Tambur kilit kolu','Steel_Brushed',plate(round([[-.006,.312],[.002,.312],[.020,.292],[.012,.286]],.003),.0612,.0632,.0003),{d:'z+',k:9,m:'S355',s:'Makaralı'});
 P('Vites geri getirme yayı','Steel_Brushed',spring([-.085,.305,.053],[-.085,.305,.0565],.010,.0009,2),{d:'z+',k:10,m:'SPR',s:'Tel Ø1,8 mm',t:'Satın alma'});
 SEAL(.007,.012,.006,[[[-.085,.305,-.0555],Zn]],{n:'Vites mili keçesi',k:11});}
A('Sağ karter','z+',{k:1});
P('Sağ karter gövdesi','Engine_Dark',half(1),{cut:spigot(),d:null,m:'ALD',s:'İşlenmiş yatak yuvaları'});
P('Merkezleme pimi','Steel_Brushed',ring(O,Z,.004,.005,.012,12),{at:[Tm(-.128,.335,-.004),Tm(.19,.275,-.004)],d:'z-',m:'C100',s:'Ø10×12 mm',t:'Standart',int:1});
P('Yağ süzgeci','Steel_Brushed',[box([.03,.2625,.02],[.06,.006,.03],.001)],{d:'y-',m:'X5',s:'Tel örgü 0,5 mm',int:1});
A('Sol karter','z-',{k:1});
P('Karter contası','Gasket',cadWall(-.0006,.0002),{cut:spigot(),d:'z+',m:'PAP',s:'0,5 mm',t:'Satın alma',int:1});
P('Sol karter gövdesi','Engine_Dark',half(-1),{cut:spigot(),d:null,m:'ALD',s:'İşlenmiş yatak yuvaları'});
BOLT('M6×75',js.map(([x,y])=>[[x,y,-.0562],Zn]),{n:'Karter birleştirme cıvatası'});
P('Yağ boşaltma tapası','Bolt_Zinc',[turned([.02,.250,-.03],[0,-1,0],[[0,-.012],[.006,-.012],[.006,0],[.0105,0],[.0105,.002],[.0085,.002],[.0085,.009],[0,.009]],12)],{d:'y-',m:'B88',s:'M12×1,5',t:'Standart'});
P('Tapa pulu','Copper',ring([.02,.2502,-.03],[0,-1,0],.006,.010,.0012,16,.0002),{d:'y-',k:3.5,m:'CU',s:'12×20×1,5',t:'Standart'});
/* silindir */
const blk=rect(-.058,-.071,.058,.056,.016),tun=rect(-.054,-.068,.054,-.0565,.003),bore=(r,n=28)=>circ(0,0,r,n),sh=st.map(([x,z])=>circ(x,z,.0052,10));
A('Silindir',U,{k:1});
P('Silindir taban contası','Gasket',slab(.0882,.0888,rect(-.062,-.071,.062,.056,.012),[bore(.0445),tun,...sh],0),{d:Un,m:'PAP',s:'0,5 mm',t:'Satın alma'});
P('Silindir bloğu','Engine_Dark',[slab(.089,.097,blk,[bore(.0416),tun,...sh],.001),slab(.097,.146,rect(-.055,-.071,.055,.0545,.010),[bore(.0416),tun,...sh],0),...[0,1,2,3].map(i=>slab(.101+i*.0105,.1055+i*.0105,rect(-.060,-.0725,.060,.058,.018),[bore(.0416),tun,...sh],.0008)),slab(.146,.1535,blk,[bore(.0416),tun,...sh],.001),cyl(E(.125,.05,.02),E(.125,.068,.02),.011,14)],{d:null,m:'ALD',s:'77×53,6 mm, su soğutmalı'});
P('Silindir gömleği','Steel_Brushed',ring(E(.070),U,.0385,.0415,.0835,36),{d:U,m:'GG',s:'Ø77 H6, honlu',int:1});
P('Silindir merkezleme burcu','Steel_Brushed',ring(O,Y,.0052,.0065,.010,12),{at:[onDir(E(.084,-.047,.046),U),onDir(E(.084,.047,-.046),U)],d:Un,m:'C100',s:'Ø13×10',t:'Standart',int:1});
P('Zincir kılavuzu, ön','Plastic_Black',tube([E(.030,.0242,-.061),E(.10,.0370,-.061),E(.19,.0532,-.061)],.0035,10,6),{d:v,m:'PA',s:'Sabit kızak',int:1});
P('Zincir gergi kızağı, arka','Plastic_Black',tube([E(.030,-.0242,-.061),E(.10,-.0368,-.061),E(.19,-.0524,-.061)],.0035,10,6),{d:v.clone().negate(),m:'PA',s:'Yaylı kızak',int:1});
P('Zincir gergisi','Alu_Cast',[box([0,0,0],[.012,.030,.022],.002).applyMatrix4(M4(.13)).translate(-v.x*.064,-v.y*.064,-.056),cyl(E(.13,-.066,-.056),E(.13,-.084,-.056),.007,12)],{d:v.clone().negate(),m:'ALD',s:'Otomatik, yaylı',t:'Satın alma'});
P('Zincir gergi contası','Gasket',box([0,0,0],[.0008,.030,.022],.0001).applyMatrix4(M4(.13)).translate(-v.x*.0576,-v.y*.0576,-.056),{d:v.clone().negate(),k:6.5,m:'PAP',s:'0,8 mm',t:'Satın alma'});
/* kafa */
A('Silindir kapağı',U,{k:2});
const hd=rect(-.066,-.073,.066,.060,.014),vp=[[-.0165,.0155],[-.0165,-.0155],[.0175,.0145],[.0175,-.0145]];
P('Silindir kapak contası','Steel_Brushed',slab(.1537,.1547,blk,[bore(.0392),tun,...sh],0),{d:Un,m:'MLS',s:'1,0 mm, MLS',t:'Satın alma'});
const port=(x0,x1,h0,h1,r)=>tube([E(h0,x0),E(h1,(x0+x1)/2),E(h1,x1)],r,8,14);
P('Silindir kapağı','Alu_Cast',[slab(.155,.165,hd,[bore(.034),tun,...sh],.001),slab(.165,.214,hd,[inset(hd,.0065)],0),slab(.196,.201,inset(hd,.006),[tun,...sh,bore(.0085,14),...vp.map(([x,z])=>circ(x*1.35,z,.0045,10))],0),slab(.214,.222,hd,[inset(hd,.010)],.001),port(-.018,-.080,.166,.186,.0165),port(.018,.078,.166,.180,.0155),plate([[-.03,-.018],[.03,-.018],[.03,.018],[-.03,.018]],0,.007,.001,[circ(0,0,.0155,16)]).rotateY(PI/2).applyMatrix4(M4(.180)).translate(v.x*.074,v.y*.074,0),plate([[-.03,-.02],[.03,-.02],[.03,.02],[-.03,.02]],0,.007,.001,[circ(0,0,.0165,16)]).rotateY(PI/2).applyMatrix4(M4(.186)).translate(-v.x*.081,-v.y*.081,0),ring(E(.158),U,.007,.0095,.042,16),...[-.033,.034].flatMap(x=>[-.042,.040].map(z=>box([0,.0232,0],[.036,.0465,.013],.0004).applyMatrix4(M4(.2005)).translate(v.x*x,v.y*x,z))),cyl([.103,.573,.044],[.103,.573,.0605],.009,12,.0002),cyl([.103,.573,-.0738],[.103,.573,-.056],.009,12,.0002)],{d:null,m:'ALD',s:'DOHC, 4 supap',cut:[-.033,.034].map(x=>cyl(E(.2475,x,-.070),E(.2475,x,.053),.0095,24,.0001))});
const vd=[-.20,-.20,.21,.21];const vdir=i=>u.clone().multiplyScalar(Math.cos(vd[i])).addScaledVector(v,Math.sin(vd[i])).normalize();const vb=i=>E(.159,vp[i][0],vp[i][1]);
const vat=(is,h)=>is.map(i=>onDir(vb(i).addScaledVector(vdir(i),h),vdir(i)));const vdd=is=>is.map(i=>vdir(i));
P('Supap baga halkası','Gear_Steel',ring(O,Y,.0105,.0145,.005,20),{at:vat([0,1,2,3],-.001),d:Un,m:'GG',s:'Sinter, 45°',int:1});
P('Emme supabı','Chrome',turned(O,Y,[[0,0],[.0145,0],[.0145,.0012],[.012,.004],[.005,.009],[.0025,.016],[.0025,.080],[0,.080]],20),{at:vat([0,1],-.001),d:Un,m:'X45',s:'Tabla Ø29, sap Ø5',int:1});
P('Egzoz supabı','Exhaust_Steel',turned(O,Y,[[0,0],[.0125,0],[.0125,.0012],[.0105,.004],[.005,.009],[.0025,.016],[.0025,.080],[0,.080]],20),{at:vat([2,3],-.001),d:Un,m:'X45',s:'Tabla Ø25, sap Ø5',int:1});
P('Supap kılavuzu','Copper',ring(O,Y,.0026,.005,.032,12),{at:vat([0,1,2,3],.020),d:U,m:'CUZ',s:'Ø5×10×32',int:1});
P('Supap lastiği','Rubber',ring(O,Y,.0026,.0058,.007,12),{at:vat([0,1,2,3],.050),d:U,m:'FKM',s:'Ø5',t:'Standart',int:1});
P('Supap yayı','Body_Bone',spring(O,[0,.030,0],.0100,.0016,5,5),{at:vat([0,1,2,3],.042),d:U,m:'SPR',s:'Tel Ø3,2, 5 sarım, 400 N açık',t:'Satın alma',int:1});
P('Yay tablası','Gear_Steel',turned(O,Y,[[.003,0],[.007,0],[.0085,.002],[.0118,.002],[.0118,.004],[.003,.004],[.003,0]],16),{at:vat([0,1,2,3],.072),d:U,m:'C42',s:'Ø23,6',int:1});
P('Supap tırnağı','Steel_Brushed',ring(O,Y,.0024,.0032,.004,10,.0001),{at:vat([0,1,2,3],.0745),d:U,m:'C16',s:'2 yarım, Ø5',t:'Standart',int:1});
P('Supap ayar şimi','Chrome',cyl(O,[0,.0018,0],.0045,14,.0002),{at:vat([0,1,2,3],.0792),d:U,m:'C100',s:'Ø9, 0,05 mm kademeli',t:'Standart',int:1});
P('Supap itici fincanı','Chrome',turned(O,Y,[[.0125,-.012],[.0135,-.012],[.0135,.006],[0,.006],[0,.004],[.0125,.004],[.0125,-.012]],20),{at:vat([0,1,2,3],.0775),d:U,m:'C16',s:'Ø27',int:1});
P('Buji','Body_Bone',[turned(E(.150),U,[[0,0],[.004,0],[.005,.001],[.005,.018],[.0088,.019],[.0088,.030],[.0055,.031],[.0045,.056],[.002,.057],[.002,.066],[0,.066]],12)],{d:U,m:'ELK',s:'M10×1, ısı değeri 8',t:'Standart',int:1,kg:.04});
BOLT('M10×140',st.map(([x,z])=>[E(.2015,x,z),U]),{n:'Silindir kapak saplaması',mat:'Gear_Steel',int:1});
P('Emme manifoldu contası','Gasket',ring(E(.186,-.0815),[-v.x,-v.y,0],.0168,.020,.0012,20,.0002),{d:v.clone().negate(),m:'FKM',s:'O-ring 34×3',t:'Standart'});
P('Hararet müşürü','Copper',[cyl(E(.176,-.035,.060),E(.176,-.035,.076),.006,8),cyl(E(.176,-.035,.076),E(.176,-.035,.090),.0045,8)],{d:'z+',m:'ELK',s:'M12×1,5 NTC',t:'Satın alma',kg:.03});
/* eksantrik */
A('Eksantrik ve kapak',U,{k:3});
{const cx=[-.033,.034],h=.2475;const lobe=(c,a,z)=>{const o=arcs(c,0,.0125,a+PI/2,a+PI*1.5,10).slice(0,11);for(let i=0;i<=5;i++){const q=a-.9+i*.36;o.push([c.x+Math.cos(a)*.0125+Math.cos(q)*.0052,c.y+Math.sin(a)*.0125+Math.sin(q)*.0052])}return plate(o,z-.0055,z+.0055,.0006)};
 const pts=[];const sc=[[E(h,cx[0]),.022],[E(h,cx[1]),.022],[C,.0112]];for(const[c,r]of sc)for(let i=0;i<28;i++){const a=i/28*2*PI;pts.push([c.x+Math.cos(a)*(r+.0032),c.y+Math.sin(a)*(r+.0032)])}const ho=hull(pts);
 ['emme','egzoz'].forEach((n,i)=>{const c=E(h,cx[i]);P(`Eksantrik mili, ${n}`,'Gear_Steel',[cyl(at(c,-.066),at(c,.052),.0095,16),...[-.0155,.0155].map(z=>lobe(c,i?2.4:.9,z)),ring(at(c,-.036),Z,.009,.0125,.003,18),ring(at(c,.030),Z,.009,.0125,.003,18)],{d:null,m:'GG',s:`Kalkma ${i?'8,1':'8,8'} mm`,int:1});});
 P('Eksantrik dişlisi','Gear_Steel',gear(V(0,0),.022,32,-.0025,.0025,.0095,[0,1,2,3].map(j=>circ(Math.cos(j*PI/2)*.0145,Math.sin(j*PI/2)*.0145,.0035,8))),{at:cx.map(x=>{const c=E(h,x);return Tm(c.x,c.y,-.061)}),d:'z-',m:'C16',s:'Z32',int:1});
 P('Eksantrik zinciri','Chain_Steel',plate(ho,-.0645,-.0575,0,[inset(ho,.0045)]),{d:'z-',m:'C42',s:'Sessiz tip, 118 bakla',t:'Satın alma',int:1});
 P('Eksantrik krank dişlisi','Gear_Steel',gear(C,.0112,16,-.0645,-.0575,.0085),{d:'z-',m:'C16',s:'Z16',int:1});
 P('Eksantrik yatak kepi','Alu_Cast',[box([0,0,0],[.036,.012,.013],.0015)],{at:cx.flatMap(x=>[-.042,.040].map(z=>M4(h+.0065).clone().premultiply(Tm(v.x*x,v.y*x,z)))),d:U,m:'ALD',s:'Hat işlemeli',int:1});
 BOLT('M6×45',cx.flatMap(x=>[-.042,.040].flatMap(z=>[-.0135,.0135].map(q=>[E(h+.0128,x+q,z),U]))),{n:'Yatak kepi cıvatası',soc:1,int:1});
 P('Külbütör kapak contası','Rubber',slab(.2222,.2238,hd,[inset(hd,.005)],0),{d:U,m:'NBR',s:'Profil 5×1,6',t:'Satın alma'});
 const cov=o=>o;P('Külbütör kapağı','Engine_Dark',[slab(.224,.274,hd,[inset(hd,.004)],0),slab(.274,.278,hd,[circ(0,0,.0135,16)],.0015),...cx.map(x=>loft([-.066,-.058,.044,.052].map((z,i)=>Array.from({length:14},(_,j)=>{const a=j/14*2*PI,r=i%3?.0272:.022;return E(.2550+Math.sin(a)*r,x+Math.cos(a)*r,z)})))),ring(E(.258),U,.0135,.017,.024,20)],{d:U,m:'ALD',s:'Et kalınlığı 4 mm',cut:[cyl(E(.215),E(.300),.0131,24,.0001),...cx.flatMap(x=>[cyl(E(h,x,-.0670),E(h,x,.0535),.0228,24,.0001),cyl(E(h,x,-.0670),E(h,x,-.0555),.0262,24,.0001)])]});
 P('Kapak cıvata lastiği','Rubber',ring(O,Y,.0035,.0075,.003,12),{at:[[-.055,-.03],[.055,-.03],[-.055,.045],[.055,.045]].map(([x,z])=>onDir(E(.278,x,z),U)),d:U,m:'NBR',s:'Ø15×3',t:'Standart'});
 BOLT('M6×70',[[-.055,-.03],[.055,-.03],[-.055,.045],[.055,.045]].map(([x,z])=>[E(.281,x,z),U]),{n:'Külbütör kapak cıvatası'});
 P('Bujiye oturan bobin','Plastic_Black',[turned(E(.222),U,[[0,0],[.009,0],[.0095,.03],[.0125,.032],[.0125,.060],[.016,.061],[.016,.078],[.013,.082],[0,.082]],18),box([0,0,0],[.022,.014,.018],.002).applyMatrix4(M4(.294)).translate(-v.x*.020,-v.y*.020,0)],{d:U,m:'ELK',s:'12 V kalem bobin',t:'Satın alma',kg:.12});}
/* debriyaj */
A('Debriyaj','z+',{k:2,int:1});
{const q=(r0,r1,z,w)=>ring(at(MA,z),Z,r0,r1,w,32,.0002);const tabs=(r,n,z,w)=>Array.from({length:n},(_,i)=>{const a=i/n*2*PI;return box([MA.x+Math.cos(a)*r,MA.y+Math.sin(a)*r,z+w/2],[.006,.010,w],.0003,[0,0,a])});
 P('Debriyaj sepeti yatağı','Gear_Steel',q(.0121,.016,.058,.012),{d:null,m:'C100',s:'İğneli, 24×32×12',t:'Standart'});
 P('Debriyaj sepeti','Alu_Cast',[q(.017,.066,.0695,.0035),...Array.from({length:10},(_,i)=>plate(arcs(MA,.0632,.0665,i*PI/5+.12,i*PI/5+PI/5-.10,4),.073,.103,.0003))],{d:'z+',m:'ALD',s:'10 kanallı'});
 P('Birincil çevrilen dişli','Gear_Steel',gear(MA,.0761,76,.0585,.0675,.017,Array.from({length:6},(_,i)=>circ(MA.x+Math.cos(i*PI/3)*.045,MA.y+Math.sin(i*PI/3)*.045,.011,12))),{d:'z+',k:.5,m:'C16',s:'Z76, m2, oran 3,04'});
 P('Debriyaj göbeği','Alu_Cast',[q(.0121,.018,.0735,.022),q(.017,.058,.0735,.0025),plate(Array.from({length:72},(_,i)=>{const a=i/72*2*PI,r=i%2?.0405:.043;return[MA.x+Math.cos(a)*r,MA.y+Math.sin(a)*r]}),.076,.099,0,[circ(MA.x,MA.y,.038,28)]),...[0,1,2,3].map(i=>cyl([MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265,.0755],[MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265,.1080],.0062,12,.0004))],{d:'z+',m:'ALD',s:'36 frezeli'});
 const fz=i=>.0762+i*.0037;P('Sürtünme diski','Friction',[ring([MA.x,MA.y,0],Z,.0465,.0615,.0024,32,.0002),...tabs(.0640,10,0,.0024)],{at:[0,1,2,3,4,5,6].map(i=>Tm(0,0,fz(i))),d:'z+',k:4,m:'FR',s:'Ø123×93×2,4',t:'Satın alma'});
 P('Çelik debriyaj diski','Steel_Brushed',[ring([MA.x,MA.y,0],Z,.0435,.0605,.0012,32,.0002)],{at:[0,1,2,3,4,5].map(i=>Tm(0,0,fz(i)+.00245)),d:'z+',k:5,m:'S355',s:'Ø121×87×1,2',t:'Satın alma'});
 P('Baskı plakası','Alu_Cast',[plate(circ(MA.x,MA.y,.061,40),.1022,.1057,.0004,[circ(MA.x,MA.y,.013,20),...[0,1,2,3].map(i=>circ(MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265,.0095,16))]),...[0,1,2,3].map(i=>ring([MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265,.0960],Z,.0068,.0113,.0018,16)),...[0,1,2,3].map(i=>ring([MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265,.0960],Z,.0095,.0113,.0075,16))],{d:'z+',m:'ALD',s:'4 yaylı'});
 const sp=[0,1,2,3].map(i=>[MA.x+Math.cos(i*PI/2+.6)*.0265,MA.y+Math.sin(i*PI/2+.6)*.0265]);
 P('Debriyaj yayı','Steel_Brushed',spring(O,[0,.0105,0],.0080,.0014,3.5,5),{at:sp.map(([x,y])=>onDir([x,y,.0979],Z)),d:'z+',m:'SPR',s:'Tel Ø2,8, montajda 310 N',t:'Satın alma'});
 P('Debriyaj yay pulu','Steel_Brushed',ring(O,Y,.0032,.0110,.0013,16,.0002),{at:sp.map(([x,y])=>onDir([x,y,.1084],Z)),d:'z+',m:'S355',s:'Ø22×6,4×1,3',t:'Standart'});
 BOLT('M6×25',sp.map(([x,y])=>[[x,y,.1098],Z]),{n:'Debriyaj yay cıvatası'});
 P('Debriyaj itme mantarı','Chrome',[cyl(at(MA,.099),at(MA,.112),.008,16)],{d:'z+',m:'C100',s:'Ø16×13'});
 NUT(18,[[at(MA,.0960),Z]],{n:'Debriyaj göbek somunu',k:5.5});DZ(.004)}
/* yaglama */
A('Yağlama','y-',{int:1});
{const o=V(.045,.292);
 P('Yağ pompası gövdesi','Alu_Cast',[ring(at(o,.0565),Z,.0195,.024,.012,24),plate(circ(o.x,o.y,.024,24),.0685,.0715,.0005,[circ(o.x,o.y,.004,10)]),...pb.map(([x,y])=>cyl([x,y,.0565],[x,y,.0715],.0070,12,.0002))],{d:null,m:'ALD',s:'Trokoid tip'});
 P('Pompa dış rotoru','Gear_Steel',plate(circ(o.x,o.y,.019,28),.0575,.068,.0003,[Array.from({length:40},(_,i)=>{const a=i/40*2*PI,r=.0125+.002*Math.cos(5*a);return[o.x+.0015+Math.cos(a)*r,o.y+Math.sin(a)*r]})]),{d:'z-',m:'C16',s:'5 loblu, sinter',t:'Satın alma'});
 P('Pompa iç rotoru','Chrome',plate(Array.from({length:40},(_,i)=>{const a=i/40*2*PI,r=.0105+.0018*Math.cos(4*a);return[o.x+Math.cos(a)*r,o.y+Math.sin(a)*r]}),.0578,.0677,.0003,[circ(o.x,o.y,.004,10)]),{d:'z-',m:'C16',s:'4 loblu, sinter',t:'Satın alma'});
 P('Pompa mili','Chrome',cyl(at(o,.056),at(o,.083),.004,10),{d:'z+',m:'C42',s:'Ø8×27'});
 P('Pompa dişlisi','Plastic_Black',gear(o,.024,30,.0755,.0815,.004),{d:'z+',m:'PA',s:'Z30',t:'Satın alma'});
 BOLT('M6×30',pb.map(([x,y])=>[[x,y,.0715],Z]),{n:'Pompa cıvatası'});
 P('Basınç tahliye valfi','Steel_Brushed',[cyl([.09,.285,.0565],[.09,.285,.078],.006,12)],{d:'x+',m:'C42',s:'Açma 5,5 bar',t:'Satın alma'});}
/* sag kapak */
A('Sağ kapak ve su pompası','z+',{k:4});
{const o=round([[-.092,.484],[-.116,.43],[-.116,.352],[-.075,.264],[.10,.254],[.208,.300],[.206,.385],[.170,.430],[.085,.448],[.030,.486]],.030,4);const cb=circ(MA.x,MA.y,.068,32),wp=V(BA.x,BA.y);
 P('Sağ kapak contası','Gasket',plate(o,.0562,.0568,0,[inset(o,.007)]),{d:'z-',m:'PAP',s:'0,5 mm',t:'Satın alma'});
 P('Sağ karter kapağı','Alu_Cast',[...dish(o,.057,.088,.004,[cb,circ(wp.x,wp.y,.014,16)]),plate(cb.map(([x,y])=>[MA.x+(x-MA.x)*1.09,MA.y+(y-MA.y)*1.09]),.084,.097,.001,[cb]),ring(at(wp,.084),Z,.014,.031,.007,24),...bp.map(([x,y])=>cyl([x,y,.058],[x,y,.0885],.0075,10,.001)),...[.332,.278].map(y=>cyl([.112,y,.068],[.112,y,.087],.0062,10,.0002))],{d:null,m:'ALD',s:'Et kalınlığı 4 mm'});
 BOLT('M6×45',bp.map(([x,y])=>[[x,y,.0887],Z]),{n:'Sağ kapak cıvatası'});
 P('Debriyaj kapağı contası','Rubber',ring(at(MA,.0971),Z,.068,.0705,.0012,36,.0002),{d:'z+',m:'NBR',s:'O-ring 138×2',t:'Standart'});
 P('Debriyaj kapağı','Engine_Dark',[turned(at(MA,.0982),Z,[[.068,0],[.0745,0],[.0745,.004],[.068,.012],[.062,.022],[.056,.025],[0,.0255],[0,.0225],[.054,.022],[.059,.019],[.065,.010],[.068,0]],44)],{d:'z+',m:'ALD',s:'Ø149'});
 P('Debriyaj kapak göbeği','Alu_Cast',turned(at(MA,.1235),Z,[[0,0],[.030,0],[.030,.0015],[.028,.003],[0,.003]],28),{d:'z+',m:'A60',s:'Ø60×3, eloksal'});
 BOLT('M6×20',[0,1,2,3,4,5].map(i=>{const a=i*PI/3+.3;return[[MA.x+Math.cos(a)*.0712,MA.y+Math.sin(a)*.0712,.1022],Z]}),{n:'Debriyaj kapak cıvatası'});
 P('Yağ doldurma tapası','Fork_Amber',turned([.115,.405,.086],Z,[[0,.016],[.010,.016],[.012,.013],[.012,.003],[.008,.003],[.008,-.006],[0,-.006]],10),{d:'z+',m:'A60',s:'M20×2,5'});
 P('Yağ filtresi','Friction',[ring([.112,.305,.074],Z,.008,.019,.022,24)],{d:'z+',m:'PAP',s:'Kağıt eleman Ø38×22',t:'Satın alma',int:1});
 P('Yağ filtre kapağı','Alu_Cast',turned([.112,.305,.088],Z,[[0,.011],[.020,.011],[.024,.007],[.026,0],[0,0]],24),{d:'z+',m:'ALD',s:'Ø52'});
 BOLT('M6×20',[[[.112,.332,.0905],Z],[[.112,.278,.0905],Z]],{n:'Filtre kapak cıvatası'});
 SEAL(.0075,.014,.007,[[at(wp,.0875),Z]],{n:'Su pompası mekanik keçesi',m:'FKM',d:'z+',int:1});
 P('Su pompası pervanesi','Plastic_Black',[cyl(at(wp,.0925),at(wp,.0945),.020,20,.0005),...[0,1,2,3,4,5].map(i=>box([wp.x+Math.cos(i*PI/3)*.012,wp.y+Math.sin(i*PI/3)*.012,.099],[.016,.0018,.009],.0003,[0,0,i*PI/3+.5])),cyl(at(wp,.0945),at(wp,.104),.005,10)],{d:'z+',m:'PA',s:'Ø40, 6 kanat',t:'Satın alma',int:1});
 P('Su pompası kapağı','Alu_Cast',[turned(at(wp,.0915),Z,[[.0235,0],[.031,0],[.031,.004],[.0265,.006],[.025,.016],[.020,.018],[0,.018],[0,.0155],[.019,.0155],[.0225,.014],[.0235,0]],28),tube([[wp.x,wp.y,.107],[wp.x+.012,wp.y+.002,.116],[wp.x+.030,wp.y+.010,.118]],.0095,8,12),tube([[wp.x-.012,wp.y+.016,.101],[wp.x-.016,wp.y+.040,.099]],.008,3,12)],{d:'z+',m:'ALD',s:'Giriş Ø19, çıkış Ø16'});
 BOLT('M6×25',[[1,1],[-1,1],[-.9,-1.05],[1.05,-.9]].map(([a,b])=>[[wp.x+a*.0205,wp.y+b*.0205,.0957],Z]),{n:'Su pompası cıvatası'});}
/* sol taraf */
A('Marş grubu',[-.3,1,0],{k:1});
{const sm=V(-.046,.487),i1=V(.0161,.4249),i2=V(-.0123,.4527);
 P('Marş motoru','Engine_Dark',[cyl(at(sm,-.050),at(sm,.045),.0235,24,.003),cyl(at(sm,.045),at(sm,.056),.019,20,.003),box([sm.x-.004,sm.y+.024,.02],[.016,.012,.018],.002),plate(rect(sm.x-.036,sm.y-.030,sm.x+.037,sm.y-.012,.004),-.054,-.048,.001)],{d:null,m:'ELK',s:'12 V, 0,6 kW',t:'Satın alma',kg:1.35});
 P('Marş pinyonu','Gear_Steel',[gear(sm,.009,10,-.0735,-.062,0),cyl(at(sm,-.062),at(sm,-.05),.005,10)],{d:'z-',m:'C16',s:'Z10',int:1});
 P('Marş O-ringi','Rubber',ring(at(sm,-.0552),Z,.0125,.0145,.002,20,.0005),{d:'z-',m:'NBR',s:'25×2',t:'Standart'});
 P('Tork sınırlayıcı dişli','Gear_Steel',[gear(i2,.0378,42,-.0725,-.0675,.005),gear(i2,.014,14,-.080,-.0725,.005)],{d:'z-',m:'C16',s:'Z42/14',int:1});
 P('Avara marş dişlisi','Gear_Steel',gear(i1,.026,26,-.0795,-.0745,.005),{d:'z-',m:'C16',s:'Z26',int:1});
 P('Avara mili','Chrome',cyl([0,0,-.088],[0,0,-.060],.0048,10),{at:[Tm(i1.x,i1.y,0),Tm(i2.x,i2.y,0)],d:'z-',m:'C16',s:'Ø9,6×28',int:1});
 BOLT('M6×18',[[[-.019,.466,-.0541],Zn],[[-.072,.462,-.0541],Zn]],{n:'Marş motoru cıvatası',d:'z-'});}
A('Alternatör ve sol kapak','z-',{k:3});
{const o=round([[-.068,.492],[-.062,.44],[-.036,.396],[-.036,.335],[.0,.292],[.03,.283],[.125,.285],[.158,.325],[.158,.40],[.12,.44],[.05,.468],[-.028,.514]],.03,4);
 P('Marş kavrama dişlisi','Gear_Steel',gear(C,.0578,58,-.0735,-.0685,.0088,Array.from({length:6},(_,i)=>circ(C.x+Math.cos(i*PI/3)*.04,C.y+Math.sin(i*PI/3)*.04,.009,10))),{d:null,m:'C16',s:'Z58',int:1});
 P('Tek yönlü kavrama','Gear_Steel',[ring(at(C,-.0765),Z,.022,.034,.0028,24,.0004),...Array.from({length:12},(_,i)=>cyl([C.x+Math.cos(i*PI/6)*.028,C.y+Math.sin(i*PI/6)*.028,-.0768],[C.x+Math.cos(i*PI/6)*.028,C.y+Math.sin(i*PI/6)*.028,-.0735],.003,6,.0002))],{d:'z-',m:'C100',s:'12 makaralı',t:'Satın alma',int:1});
 P('Rotor (volan)','Steel_Brushed',[ring(at(C,-.103),Z,.047,.053,.026,36),plate(circ(C.x,C.y,.053,36),-.0800,-.0768,.0005,[circ(C.x,C.y,.0120,14)]),turned(at(C,-.0768),Zn,[[.00855,0],[.0145,0],[.0145,.0182],[.0069,.0182],[.00855,.0052],[.00855,0]],20)],{d:'z-',m:'MAG',s:'Ø106, 12 kutup',t:'Satın alma',int:1});
 P('Stator','Copper',[plate(Array.from({length:72},(_,i)=>{const a=i/72*2*PI,r=i%6<4?.045:.030;return[C.x+Math.cos(a)*r,C.y+Math.sin(a)*r]}),-.100,-.084,.001,[circ(C.x,C.y,.0165,20)])],{d:'z-',m:'ELK',s:'12 kutup, 340 W',t:'Satın alma',int:1,kg:.95});
 P('Krank konum sensörü','Plastic_Black',box([C.x+.064,C.y+.012,-.092],[.014,.026,.016],.002),{d:'x+',m:'ELK',s:'Endüktif',t:'Satın alma',int:1,kg:.04});
 NUT(12,[[at(C,-.1035),Zn]],{n:'Rotor somunu',int:1});
 P('Sol kapak contası','Gasket',plate(o,-.0568,-.0562,0,[inset(o,.006)]),{d:'z-',m:'PAP',s:'0,5 mm',t:'Satın alma'});
 P('Sol karter kapağı','Alu_Cast',[...lbp.map(([x,y])=>cyl([x,y,-.1070],[x,y,-.0572],.0072,10,.0002)),...dish(o,-.057,-.108,.0035,[circ(C.x,C.y,.050,36)]),plate(circ(C.x,C.y,.056,40),-.111,-.1075,.0012,[circ(C.x,C.y,.050,36)])],{d:'z-',m:'ALD',s:'Et kalınlığı 3,5 mm'});
 P('Alternatör yuvarlak kapağı','Engine_Dark',[turned(at(C,-.109),Zn,[[0,.0105],[.034,.0105],[.044,.008],[.0495,.0015],[.0495,-.003],[.046,-.003],[.042,.0045],[.033,.007],[0,.007]],40)],{d:'z-',m:'ALD',s:'Ø99'});
 P('Zamanlama tapası','Steel_Brushed',turned(at(C,-.1195),Zn,[[0,.003],[.010,.003],[.012,0],[0,0]],6),{d:'z-',m:'A60',s:'M22×1,5'});
 BOLT('M6×65',lbp.map(([x,y])=>[[x,y,-.1082],Zn]),{n:'Sol kapak cıvatası'});}
}
