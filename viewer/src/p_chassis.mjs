import {T,V,PI,lerp,S,A,P,LR,BOLT,NUT,BRG,SEAL,CLAMPS,Tm,onDir,ring,spring,gear,inset,dish,rect,arcs,hull,turned,cyl,plate,round,circ,box,body,tube,loft,fender,panel,mirror,stations,O,Z,Zn,Y,v3} from './core.mjs';
import {C,CO,E,u,v} from './p_engine.mjs';
export const FA=V(.72,.347),RA=V(-.72,.325),ax=V(-Math.sin(.48),Math.cos(.48)),pf=V(ax.y,-ax.x);
export const F=(t,o=0,z=0)=>{const p=FA.clone().addScaledVector(pf,-.03+o).addScaledVector(ax,t);p.z=z;return p};
const AX=ax.toArray(),AN=ax.clone().negate().toArray(),H1=F(.605,-.035),H0=F(.72,-.035);
const s2=(p,d1=Z)=>[[p,d1],[[p[0],p[1],-p[2]],[d1[0],d1[1],-d1[2]]]];
const duz=(a,b,k=[.22,.44])=>[a,...k.map(t=>a.map((x,i)=>x+(b[i]-x)*t))]; // bogaz agizlamasi icin duz giris
export function frame(){
S('Şasi',null);
A('Ana şasi (kaynaklı)',null);
P('Direksiyon boğazı','Frame_Paint',ring(H1,ax,.0235,.030,H1.distanceTo(H0),24,.002),{d:AX,m:'CRM',s:'Ø60×6,5 mm, 27,5°'});
LR('Üst ana boru','Frame_Paint',tube([...duz([H0.x+.004,H0.y-.014,.019],[.22,.835,.075]),[.22,.835,.075],[.05,.755,.098],[-.09,.66,.096],[-.145,.56,.082],[-.158,.485,.068]],.0165,24,10),{d:'z+',m:'CRM',s:'Ø33×2,5 mm',w:.0025});
LR('Ön alt boru ve beşik','Frame_Paint',tube([...duz([H1.x-.005,H1.y+.02,.018],[.337,.80,.019],[.35,.7]),[.337,.80,.019],[.300,.70,.021],[.264,.56,.032],[.2745,.40,.0565],[.21,.232,.085],[.08,.215,.095],[-.08,.222,.086],[-.168,.300,.060]],.0135,28,9),{d:'z+',m:'CRM',s:'Ø27×2 mm',w:.002});
LR('Boğaz takviye borusu','Frame_Paint',tube([...duz([H1.x,H1.y+.02,.02],[.22,.75,.066]),[.22,.75,.066],[.05,.70,.096]],.0125,12,10),{d:'z+',m:'CRM',s:'Ø25×2,5 mm',w:.0025});
LR('Boğaz takviye sacı','Frame_Paint',plate([[.365,.80],[.325,.90],[.24,.835],[.28,.79]],.024,.027,.0005),{d:'z+',m:'S355',s:'3 mm lazer kesim'});
LR('Salıncak pivot plakası','Frame_Paint',plate(round([[-.200,.285],[-.148,.285],[-.146,.40],[-.142,.50],[-.150,.545],[-.188,.50],[-.200,.42]],.012),.046,.060,.002,[[-.17,.40,.0111]]),{d:'z+',m:'S355',s:'14 mm CNC'});
P('Alt travers, arka','Frame_Paint',cyl([-.17,.30,-.046],[-.17,.30,.046],.012,12),{d:'x-',m:'CRM',s:'Ø24×2×92',w:.002});
P('Alt travers, ön','Frame_Paint',cyl([.21,.234,-.085],[.21,.234,.085],.011,12),{d:'x+',m:'CRM',s:'Ø22×2×170',w:.002});
P('Orta travers','Frame_Paint',tube([[-.150,.565,-.072],[-.185,.568,-.058],[-.212,.572,-.028],[-.218,.573,0],[-.212,.572,.028],[-.185,.568,.058],[-.150,.565,.072]],.012,18,10),{d:'x-',m:'CRM',s:'Ø24×2, amortisör arkasından bombeli',w:.002});
P('Amortisör üst travers','Frame_Paint',[cyl([-.085,.715,-.098],[-.085,.715,-.034],.0155,16),cyl([-.085,.715,.034],[-.085,.715,.098],.0155,16),...[-.034,.027].map(z=>plate(round([[-.105,.70],[-.065,.70],[-.065,.735],[-.105,.735]],.008),z,z+.007,.0005,[[-.085,.715,.0052]]))],{d:'y+',m:'CRM',s:'Amortisör kulaklı'});
P('Üst travers','Frame_Paint',cyl([.20,.827,-.078],[.20,.827,.078],.010,12),{d:'y+',m:'CRM',s:'Ø20×2×156',w:.002});
LR('Arka şasi kulağı','Frame_Paint',[plate(round([[-.078,.690],[-.030,.700],[-.036,.742],[-.074,.742]],.006),.0690,.0800,.001),cyl([-.160,.52,.060],[-.160,.52,.0795],.011,14,.0004)],{d:'z+',m:'S355',s:'Kaynaklı, M8 dişli',k:30});
P('Kafa askı kulağı','Frame_Paint',[plate(round([[.082,.708],[.120,.708],[.130,.800],[.085,.785]],.006),.0515,.0612,.001),plate(round([[.082,.708],[.120,.708],[.130,.800],[.085,.785]],.006),-.0742,-.0645,.001)],{d:'y+',m:'S355',s:'Kaynaklı, M8 dişli, 2 adet set',k:31});
LR('Yolcu braket burcu','Frame_Paint',cyl([-.36,.705,.0705],[-.36,.705,.0912],.0095,14,.0004),{d:'z+',m:'S355',s:'Kaynaklı, M8 dişli',k:32});
P('Susturucu kulağı','Frame_Paint',[plate(round([[-.585,.685],[-.548,.685],[-.520,.840],[-.560,.840]],.008),.0785,.0845,.001),plate(round([[-.386,.625],[-.354,.625],[-.345,.715],[-.378,.725]],.008),.0785,.0845,.001)],{d:'z+',m:'S355',s:'Kaynaklı, 6 mm, 2 adet set',k:33});
LR('Yan kapak kulağı','Frame_Paint',cyl([-.09,.735,.094],[-.09,.735,.1105],.0075,12,.0003),{d:'z+',m:'S355',s:'Kaynaklı, M6 dişli',k:34});
LR('Direksiyon dayaması','Frame_Paint',box([.3658,.8245,.0215],[.011,.016,.012],.001),{d:'z+',m:'S355',s:'Kaynaklı, 36° dayama',k:35});
A('Arka şasi','x-');
LR('Arka şasi üst borusu','Frame_Paint',tube([[-.055,.725,.092],[-.25,.794,.078],[-.50,.831,.068],[-.74,.856,.05]],.0115,14,8),{d:'z+',m:'CRM',s:'Ø23×1,5 mm',w:.0015});
LR('Arka şasi alt destek','Frame_Paint',tube([[-.160,.52,.084],[-.27,.63,.086],[-.42,.75,.078],[-.56,.834,.064]],.0095,12,8),{d:[0,-.6,1],m:'CRM',s:'Ø19×1,5 mm',w:.0015});
P('Arka şasi traversi','Frame_Paint',[cyl([-.50,.831,-.068],[-.50,.831,.068],.009,10),cyl([-.72,.854,-.05],[-.72,.854,.05],.009,10)],{d:null,m:'CRM',s:'Ø18×1,5 mm',w:.0015});
BOLT('M8×35',[...s2([-.055,.725,.104]),...s2([-.160,.52,.0945])],{n:'Arka şasi cıvatası'});
A('Motor bağlantıları','y-');
LR('Motor ön plakası','Steel_Brushed',plate(round([[.186,.244],[.222,.246],[.271,.36],[.264,.397],[.238,.39],[.217,.302],[.186,.284]],.01),.058,.063,.001,[[.2,.262,.0052],[.2505,.375,.0052]]),{d:'z+',m:'S355',s:'5 mm lazer kesim, beşiğe kaynaklı'});
{const kp=[[.080,.56],[.125,.555],[.125,.74],[.075,.74]],kh=[[.103,.573,.0045],[.10,.725,.0045]];P('Kafa askı plakası (sağ)','Steel_Brushed',plate(round(kp,.008),.0615,.0655,.001,kh),{d:'z+',m:'S355',s:'4 mm lazer kesim'});P('Kafa askı plakası (sol)','Steel_Brushed',plate(round(kp,.008),-.0785,-.0745,.001,kh),{d:'z-',m:'S355',s:'4 mm lazer kesim'});}
P('Motor bağlama saplaması','Bolt_Zinc',cyl([0,0,-.0705],[0,0,.0705],.005,10),{at:[Tm(.2,.262,0),Tm(.2505,.375,0),Tm(-.118,.468,0)],d:'z-',m:'B109',s:'M10×1,25×141',t:'Standart'});
NUT(10,[[.2,.262],[.2505,.375],[-.118,.468]].flatMap(([x,y])=>s2([x,y,.0635])),{n:'Motor bağlama somunu'});
BOLT('M8×20',[.573,.725].flatMap((y,i)=>[[[i?.10:.103,y,.0660],Z],[[i?.10:.103,y,-.0790],Zn]]),{n:'Kafa askı cıvatası'});
A('Karter koruma','y-',{k:3});
P('Karter koruma sacı','Alu_Cast',loft(stations([[.2955,.43,.062],[.2885,.345,.085],[.264,.257,.104],[.217,.204,.115],[.15,.185,.12],[.05,.180,.115],[-.08,.186,.105]],20).map(([x,y,w],i,S)=>{const a=S[Math.max(0,i-1)],b=S[Math.min(20,i+1)],t=V(b[0]-a[0],b[1]-a[1]).normalize(),n=V(-t.y,t.x);const f=o=>Array.from({length:11},(_,j)=>{const q=j/5-1,l=.013*Math.max(0,(Math.abs(q)-.70)/.30);return V(x-n.x*(l+o),y-n.y*(l+o),w*q)});return[...f(0),...f(.004).reverse()]})),{d:null,m:'A60',s:'4 mm büküm sac'});
P('Koruma takozu','Rubber',cyl(O,[0,.012,0],.010,12),{at:[Tm(.17,.186,.06),Tm(.17,.186,-.06),Tm(-.05,.186,.06),Tm(-.05,.186,-.06)],d:'y+',m:'EPDM',s:'Ø20×12',t:'Standart'});
BOLT('M6×25',[[.17,.179],[-.05,.180]].flatMap(([x,y])=>[.06,-.06].map(z=>[[x,y,z],[0,-1,0]])),{n:'Koruma cıvatası'});
A('Ayaklıklar','z-',{k:4});
LR('Ayaklık braketi','Frame_Paint',[box([-.160,.313,.085],[.036,.034,.050],.003),plate(round([[-.172,.302],[-.138,.302],[-.138,.330],[-.172,.330]],.005),.108,.1205,.001)],{d:'z+',m:'S355',s:'Kaynaklı'});
LR('Sürücü ayaklığı','Steel_Brushed',[plate(rect(-.181,.316,-.129,.330,.004),.132,.208,.001,[rect(-.173,.319,-.137,.327)]),...Array.from({length:6},(_,i)=>[-.178,-.132].map(x=>new T.ConeGeometry(.0035,.008,4).deleteAttribute('uv').deleteAttribute('normal').translate(x,.334,.138+i*.013))).flat(),box([-.155,.323,.170],[.050,.006,.006],.001),box([-.155,.323,.128],[.018,.014,.012],.002)],{d:'z+',m:'C42',s:'52×78 mm, dişli, çinko-nikel'});
P('Ayaklık pimi','Bolt_Zinc',cyl([-.155,-.018,0],[-.155,.018,0],.004,10),{at:[Tm(0,.322,.128),Tm(0,.322,-.128)],d:'y+',m:'B88',s:'Ø8×36',t:'Standart'});
P('Ayaklık yayı','Steel_Brushed',spring([-.170,.322,.121],[-.170,.322,.134],.007,.001,3),{at:[Tm(0,0,0),Tm(0,0,-.255)],d:'x-',m:'SPR',s:'Tel Ø2',t:'Satın alma'});
P('Kopilya','Steel_Brushed',tube([[-.155,.3065,-.006],[-.155,.3065,.008]],.0011,1,6,false),{at:[Tm(0,0,.128),Tm(0,0,-.128)],d:'y-',m:'S235',s:'2×14',t:'Standart'});
LR('Yolcu ayaklık braketi','Frame_Paint',tube([[-.36,.70,.092],[-.341,.645,.094],[-.342,.595,.099],[-.350,.555,.105],[-.355,.51,.124],[-.365,.455,.134]],.008,10,8),{d:'z+',m:'S355',s:'Ø16×2 mm',w:.002});
LR('Yolcu ayaklığı','Rubber',cyl([-.366,.452,.1335],[-.366,.452,.208],.012,14,.003),{d:'z+',m:'A60',s:'Kauçuk kaplı, katlanır',w:.004});
BOLT('M8×20',s2([-.36,.705,.100]),{n:'Yolcu braket cıvatası'});
A('Yan ayak','z-',{k:5});
P('Yan ayak braketi','Frame_Paint',plate(round([[-.13,.285],[-.09,.285],[-.09,.225],[-.13,.225]],.008),-.106,-.098,.001,[[-.112,.255,.00425]]),{d:null,m:'S355',s:'8 mm, M10 dişli'});
P('Yan ayak','Frame_Paint',[tube([[-.1235,.2505,-.1139],[-.17,.240,-.1165],[-.34,.240,-.126],[-.50,.250,-.130],[-.535,.252,-.132]],.0125,14,10),ring([-.112,.255,-.1213],Z,.0056,.0140,.0148,20)],{d:'z-',m:'S355',s:'Ø25×4 mm',w:.004});
P('Yan ayak tabanı','Frame_Paint',box([-.535,.248,-.134],[.06,.007,.038],.002),{d:'x-',m:'S355',s:'60×38×7'});
P('Yan ayak yayı','Steel_Brushed',spring([-.125,.232,-.118],[-.26,.228,-.134],.0065,.0011,16,5,7),{d:'y-',m:'SPR',s:'Tel Ø2,2, 16 sarım',t:'Satın alma'});
BOLT('M10×30',[[[-.112,.255,-.1215],Zn]],{n:'Yan ayak pivot cıvatası'});
P('Yan ayak şalteri','Plastic_Black',cyl([-.112,.279,-.1065],[-.112,.279,-.1185],.009,14),{d:'z-',m:'ELK',s:'IP67, NC',t:'Satın alma',kg:.05});
}
/* ---------------- on takim ---------------- */
export function front(){
S('Ön takım ve direksiyon','x+',0);
const fz=[.098,-.098],at2=fz.map(z=>Tm(0,0,z)),L2=(g,o)=>({at:at2,...o});
A('Ön çatal','x+',{k:2});
const ty=(a,b,ro,ri,seg=22)=>ring(F(a),ax,ri,ro,b-a,seg,.001);
P('Çatal dış kovanı','Fork_Amber',[turned(F(.27),ax,[[.0225,0],[.0285,0],[.0295,.003],[.0295,.028],[.0268,.034],[.0268,.265],[.0268,.285],[.0255,.290],[.0255,.505],[.0225,.505],[.0225,0]],26)],{at:at2,d:null,m:'A75',s:'Ø59/51, eloksal'});
P('Çatal iç borusu','Chrome',[ty(.03,.570,.0205,.0180)],{at:at2,d:AN,m:'CRM',s:'Ø41×2,5, sert krom'});
P('Aks pabucu (sağ)','Alu_Cast',[turned(F(-.03,.004,.098),ax,[[0,0],[.020,0],[.0265,.006],[.0265,.072],[.0235,.085],[.0207,.085],[.0207,.062],[0,.062]],18),ring([FA.x,FA.y,.077],Z,.0101,.0175,.043,18)],{d:AN,m:'ALD',s:'Aks sıkma cıvatalı'});
P('Aks pabucu (sol)','Alu_Cast',[turned(F(-.03,.004,-.098),ax,[[0,0],[.020,0],[.0265,.006],[.0265,.072],[.0235,.085],[.0207,.085],[.0207,.062],[0,.062]],18),ring([FA.x,FA.y,-.120],Z,.0101,.0175,.043,18),plate(round([[.6265,.3712],[.6443,.287],[.6722,.2929],[.700,.330],[.690,.350],[.661,.3477],[.6531,.3628]],.003),-.092,-.080,.001)],{d:AN,k:2,m:'ALD',s:'Fren kaliperi kulaklı'});
P('Toz keçesi','Rubber',ring(F(.262),ax,.0205,.0275,.008,22),{at:at2,d:AN,k:1.1,m:'NBR',s:'41×55×8',t:'Standart'});
P('Keçe emniyet halkası','Steel_Brushed',ring(F(.2745),ax,.0212,.0226,.0015,22,.0002),{at:at2,d:AN,k:1,m:'SPR',s:'Ø45×1,5',t:'Standart',int:1});
P('Çatal yağ keçesi','Rubber',ring(F(.277),ax,.0205,.0225,.010,22),{at:at2,d:AN,k:.9,m:'NBR',s:'41×53×10',t:'Standart',int:1});
P('Kayar burç, alt','Copper',ring(F(.292),ax,.0206,.0224,.020,22),{at:at2,d:AN,k:.8,m:'PTFE',s:'Ø41×45×20',t:'Satın alma',int:1});
P('Kayar burç, üst','Copper',ring(F(.545),ax,.0206,.0224,.018,22),{at:at2,d:AN,k:.7,m:'PTFE',s:'Ø41×45×18',t:'Satın alma',int:1});
P('Amortisör kartuşu','Steel_Brushed',[ring(F(.045),ax,.0105,.013,.200,16),cyl(F(.0455),F(.068),.0112,16,.0003)],{at:at2,d:pf.toArray(),k:11,m:'A60',s:'Ø26×200 mm, strok 160',int:1});
P('Amortisör mili','Chrome',[cyl(F(.222),F(.765),.0055,10),cyl(F(.222),F(.240),.0100,14)],{at:at2,d:pf.toArray(),k:12,m:'C42',s:'Ø11, piston Ø20',int:1});
P('Çatal yayı','Steel_Brushed',spring(F(.250),F(.700),.0150,.0025,46,4,7),{at:at2,d:pf.toArray(),k:10,m:'SPR',s:'k = 4,8 N/mm, tel Ø5, 48 sarım',t:'Satın alma',int:1});
P('Yay ara burcu','Plastic_Black',ring(F(.702),ax,.013,.0175,.055,16),{at:at2,d:AX,k:7,m:'PE',s:'Ø35×55',int:1});
P('Çatal üst tapası','Alu_Cast',[turned(F(.762),ax,[[0,0],[.0222,0],[.0222,.013],[.0262,.014],[.0262,.020],[.021,.023],[0,.023]],22)],{at:at2,d:AX,k:8,m:'A60',s:'M46×1,5'});
P('Ön yük ayar vidası','Fork_Amber',turned(F(.785),ax,[[0,0],[.010,0],[.010,.005],[.0085,.007],[0,.007]],6),{at:at2,d:AX,k:9,m:'A75',s:'17 mm altıgen'});
P('Tapa O-ringi','Rubber',ring(F(.772),ax,.0222,.0240,.0018,20,.0004),{at:at2,d:AX,k:7.5,m:'NBR',s:'45×1,8',t:'Standart',int:1});
BOLT('M10×90',fz.map(z=>[F(-.0305,.004,z),AN]),{n:'Kartuş taban cıvatası',soc:1});
{const gd=z=>{const g=[];for(let i=0;i<=8;i++){const t=lerp(-.0,.262,i/8),r=.0305+(i<3?.003:0);const q=[];for(const R of[r+.003,r])for(let j=0;j<=8;j++){const a=lerp(-1.3,1.3,(R>r?j:8-j)/8);const p=F(t,Math.cos(a)*R+.002,z);p.z+=Math.sin(a)*R;q.push(p)}g.push(q)}return loft(g)};
P('Çatal muhafazası','Plastic_Black',gd(0),{at:at2,d:'x+',m:'PP',s:'3 mm enjeksiyon'});}
BOLT('M6×16',fz.flatMap(z=>[-.005,.02].map(t=>[F(t,.034,z),pf.toArray()])),{n:'Muhafaza cıvatası'});
A('Direksiyon başlığı',null);
const clamp=(t,h,w=0)=>{const bel=w?[[-.0520,.009],[-.0445,.024],[-.0315,.042],[-.0300,.066]]:[[-.056,.035],[-.036,.072]],o=round([...bel.map(([x,z])=>[x,-z]),[-.034,-.122],[-.012,-.134],[.016,-.134],[.034,-.120],[.047,-.113],[.047,-.083],[.032,-.072],[.014,-.045],[.014,.045],[.032,.072],[.047,.083],[.047,.113],[.034,.120],[.016,.134],[-.012,.134],[-.034,.122],...bel.slice().reverse()],.012,3);
 const key=(z,o)=>{const R=.0268,h2=.001,a0=Math.asin(h2/R),out=[];let done=0;for(let i=0;i<o.length;i++){const p=o[i],q=o[(i+1)%o.length];out.push(p);if(!done&&p[0]>.045&&q[0]>.045&&(p[1]-z)*(q[1]-z)<0){done=1;const s=Math.sign(p[1]-z);out.push([.047,z+s*h2]);for(let j=0;j<=40;j++){const a=s*(a0+(2*PI-2*a0)*j/40);out.push([R*Math.cos(a),z+R*Math.sin(a)])}out.push([.047,z-s*h2])}}if(!done)throw'yarik';return out};
 const g=plate(key(-.098,key(.098,o)),0,h,.0005,[[-.035,0,.0125]]);const m=new T.Matrix4().makeBasis(pf,V(0,0,1),pf.clone().cross(V(0,0,1)));const e=pf.clone().cross(V(0,0,1));g.applyMatrix4(m);return g.translate(...F(e.dot(ax)<0?t+h:t).toArray())};
P('Alt çatal köprüsü','Engine_Dark',clamp(.555,.034,1),{d:null,m:'A75',s:'CNC, kaçıklık 35 mm'});
P('Direksiyon mili','Steel_Brushed',cyl(F(.557,-.035),F(.777,-.035),.0123,16),{d:AN,m:'CRM',s:'Ø25×220',int:1});
P('Alt toz keçesi','Rubber',ring(F(.5905,-.035),ax,.013,.029,.004,22),{d:AX,m:'NBR',s:'Ø26×58×4',t:'Standart'});
const tb=(t,s)=>[turned(F(t,-.035),AX.map(x=>x*s),[[.0126,0],[.0172,0],[.0160,.012],[.0126,.012],[.0126,0]],20),turned(F(t,-.035),AX.map(x=>x*s),[[.0215,.001],[.0234,.001],[.0234,.013],[.0195,.013],[.0215,.001]],20),...Array.from({length:12},(_,i)=>{const q=i/12*2*PI,n=V(0,0,1);const p=F(t,-.035).addScaledVector(ax,s*.0015).addScaledVector(pf,Math.cos(q)*.0193).addScaledVector(n,Math.sin(q)*.0193),r=F(t,-.035).addScaledVector(ax,s*.0115).addScaledVector(pf,Math.cos(q)*.0178).addScaledVector(n,Math.sin(q)*.0178);return cyl(p,r,.0019,6,.0002)})];
P('Konik makaralı rulman, alt','Gear_Steel',tb(.6055,1),{d:AX,m:'C100',s:'25×47×15 (32005)',t:'Standart',int:1});
P('Konik makaralı rulman, üst','Gear_Steel',tb(.7195,-1),{d:AX,m:'C100',s:'25×47×15 (32005)',t:'Standart',int:1});
P('Rulman ayar somunu','Steel_Brushed',ring(F(.7215,-.035),ax,.0126,.023,.007,6),{d:AX,m:'S355',s:'M25×1, oluklu',t:'Satın alma'});
P('Üst çatal köprüsü','Engine_Dark',clamp(.735,.026),{d:AX,m:'A75',s:'CNC'});
P('Direksiyon mil somunu','Steel_Brushed',turned(F(.762,-.035),ax,[[0,0],[.021,0],[.021,.002],[.017,.003],[.017,.013],[.014,.016],[0,.016]],6),{d:AX,m:'B88',s:'M24×1',t:'Satın alma'});
BOLT('M8×30',[.098,-.098].flatMap(z=>[[.572,1],[.748,1]].map(([t])=>[F(t,.0375,z+Math.sign(z)*.0145),[0,0,Math.sign(z)]])),{n:'Köprü sıkma cıvatası',soc:1});
/* gidon */
A('Gidon ve kumandalar','y+',{k:3});
const c=F(.80,-.03),bx=c.x,by=c.y+.012;
const hf=[[bx,by,0],[bx,by,.07],[bx+.002,by+.012,.105],[bx-.012,by+.075,.185],[bx-.02,by+.092,.225],[bx-.066,by+.104,.40]],end=V(...hf[5]),st=V(...hf[4]),d=end.clone().sub(st).normalize(),da=d.toArray(),at=k=>end.clone().addScaledVector(d,-k);
P('Gidon borusu','Rim_Black',tube([...hf.slice().reverse().map(p=>[p[0],p[1],-p[2]]).slice(0,5),...hf],.0111,36,12),{d:null,m:'A75',s:'Ø22,2×2,5, genişlik 800',w:.0025});
P('Gidon yükseltici','Engine_Dark',[cyl(F(.761,-.03),V(bx+.003,by-.0135,0),.014,16),box([bx+.0038,by-.009,0],[.048,.0185,.026],.002,[0,0,.4])],{at:[Tm(0,0,.045),Tm(0,0,-.045)],d:'y-',m:'A60',s:'CNC'});
P('Gidon üst kelepçesi','Engine_Dark',box([bx-.0038,by+.009,0],[.048,.0185,.026],.003,[0,0,.4]),{at:[Tm(0,0,.045),Tm(0,0,-.045)],d:[-.38,.92,0],m:'A60',s:'CNC'});
BOLT('M8×30',[.045,-.045].flatMap(z=>[-.0165,.0165].map(q=>[[bx-.0074+q*.92,by+.0175+q*.4,z],[-.38,.92,0]])),{n:'Gidon kelepçe cıvatası',soc:1});
P('Gidon çapraz barı','Rim_Black',cyl([bx-.006,by+.058,-.165],[bx-.006,by+.058,.165],.006,10),{d:[.5,1,0],m:'A60',s:'Ø12×330'});
P('Gidon pedi','Plastic_Black',body([[-.095,-.012,.014,.013,3],[-.08,-.018,.02,.019,3],[.08,-.018,.02,.019,3],[.095,-.012,.014,.013,3]],8,14).rotateY(PI/2).translate(bx-.004,by+.058,0),{d:[.5,1,0],m:'PU',s:'190 mm, kılıflı',t:'Satın alma'});
{const pr=[[.0112,0],[.0175,0]];for(let i=0;i<7;i++){const h=.004+i*.0155;pr.push([.0165,h+.002],[.0165,h+.011],[.0152,h+.012],[.0152,h+.0145])}pr.push([.0165,.116],[.022,.117],[.022,.121],[.0112,.121],[.0112,0]);
 LR('Elcik','Rubber',turned(end,d.clone().negate(),pr,14),{d:da,m:'NR',s:'Ø22×121',t:'Satın alma'});}
P('Gaz kolu borusu','Plastic_Black',ring(at(.128),d,.0112,.0128,.124,14),{d:da,m:'PA',s:'Çeyrek tur',t:'Satın alma'});
LR('Gidon uç ağırlığı','Alu_Cast',cyl(at(-.001),at(-.016),.0125,14),{d:da,m:'S355',s:'Ø25×15'});
P('Gaz kolu gövdesi','Plastic_Black',[cyl(at(.123),at(.150),.0205,16),cyl([at(.138).x+.012,at(.138).y-.008,at(.138).z],[at(.138).x+.045,at(.138).y-.016,at(.138).z-.008],.006,8)],{d:'y-',m:'PA',s:'İki yarım, çift telli',t:'Satın alma'});
P('Kumanda kutusu, sağ','Plastic_Black',[cyl(at(.151),at(.171),.0195,16),box([at(.16).x-.016,at(.16).y+.004,at(.16).z],[.022,.034,.022],.003)],{d:[-1,.3,0],m:'ABS',s:'Marş, stop',t:'Satın alma'});
P('Stop düğmesi','Lens_Red',cyl([at(.16).x-.026,at(.16).y+.010,at(.16).z],[at(.16).x-.032,at(.16).y+.011,at(.16).z],.006,12,.001),{d:[-1,.3,0],m:'ABS',s:'Kırmızı',t:'Satın alma'});
P('Kumanda kutusu, sol','Plastic_Black',mirror(cyl(at(.123),at(.151),.0195,16)),{d:[-1,.3,0],m:'ABS',s:'Korna, sinyal, selektör',t:'Satın alma'});
P('Sinyal düğmesi','Lens_Amber',cyl([at(.137).x-.019,at(.137).y+.004,-at(.137).z],[at(.137).x-.026,at(.137).y+.006,-at(.137).z],.006,12,.001),{d:[-1,.3,0],m:'ABS',s:'3 konumlu',t:'Satın alma'});
const Pp=at(.19),lev=k=>tube([[Pp.x+.042,Pp.y-.004,Pp.z-.004],[Pp.x+.052,Pp.y-.008,Pp.z+.03],[Pp.x+.040,Pp.y-.010,Pp.z+.095],[Pp.x+.030,Pp.y-.012,Pp.z+.155],[Pp.x+.034,Pp.y-.013,Pp.z+.176]],t=>.0088-.0010*Math.sin(t*PI)+(t>.93?.0008:0),16,8);
P('Debriyaj kolu yatağı','Engine_Dark',mirror(cyl(at(.177),at(.203),.0165,14)),{d:'y+',m:'ALD',s:'Ø22,2 kelepçe'});
P('Debriyaj kolu','Alu_Cast',mirror(lev()),{d:'x+',m:'A75',s:'Dövme, kısa'});
P('Debriyaj teli','Rubber',tube([[Pp.x+.038,Pp.y,-Pp.z+.01],[Pp.x+.09,Pp.y-.02,-Pp.z+.10],[Pp.x+.10,Pp.y-.10,-.075],[.405,.95,-.062],[.27,.80,-.045],[.075,.655,-.084],[.02,.60,-.080],[-.02,.50,-.07]],.0034,34,6),{d:'z-',m:'PE',s:'Kılıflı, 1150 mm',t:'Satın alma'});
P('Gaz teli','Rubber',tube([[at(.138).x+.044,at(.138).y-.016,at(.138).z-.008],[Pp.x+.075,Pp.y-.03,Pp.z-.09],[Pp.x+.095,Pp.y-.09,.06],[.405,.955,.052],[.25,.79,.035],[.03,.66,.040]],.0032,30,6),{at:[Tm(0,0,0),Tm(0,.009,.004)],d:'z+',m:'PE',s:'Açma ve kapama, 900 mm',t:'Satın alma'});
P('Ayna çubuğu','Plastic_Black',tube([[0,-.005,0],[.002,.05,.01],[.01,.14,.05],[.002,.175,.075]],.0048,12,8),{at:[Tm(Pp.x+.001,Pp.y+.018,Pp.z)],d:'y+',m:'S235',s:'M10, Ø9,6',k:30});
P('Ayna çubuğu, sol','Plastic_Black',mirror(tube([[0,-.005,0],[.002,.05,.01],[.01,.14,.05],[.002,.175,.075]],.0048,12,8)),{at:[Tm(Pp.x+.01,Pp.y+.018,-Pp.z)],d:'y+',m:'S235',s:'M10, Ø9,6',k:30});
{const el=(h,f)=>Array.from({length:24},(_,i)=>{const a=i/24*2*PI,q=Math.cos(a),e=Math.sin(a);return V(-h,Math.sign(e)*Math.abs(e)**.8*.036*f,Math.sign(q)*Math.abs(q)**.8*.062*f)});const m=new T.Matrix4().makeRotationY(.18).setPosition(Pp.x+.012,Pp.y+.20,Pp.z+.085);
 LR('Ayna gövdesi','Plastic_Black',loft([[0,.55],[.006,.9],[.014,1],[.020,.97]].map(([h,f])=>el(h,f))).applyMatrix4(m),{d:'y+',k:31,m:'ABS',s:'124×72 mm',w:.0015,t:'Satın alma'});
 LR('Ayna camı','Mirror_Glass',loft([el(.0195,.92),el(.0212,.92)]).applyMatrix4(m),{d:[-1,.6,0],k:32,m:'GLS',s:'Dış bükey, R1200',t:'Satın alma'});}
{const hg=[];for(let i=0;i<=16;i++){const q=i/16,z=lerp(.215,.425,q),x=lerp(.140,.114,q)-.05*Math.max(0,(q-.72)/.28)**2-.02*(1-q)**4,h=(.026+.026*Math.sin(Math.min(1,q*1.25)*PI*.62))*Math.sqrt(1-Math.max(0,(q-.55)/.47)**2.4),yc=lerp(st.y,end.y,q)+.006;const a=[],b=[];for(let j=0;j<=6;j++){const w=j/3-1,X=end.x+x-.014*w*w;a.push(V(X,yc+h*w+.010,z));b.push(V(X-.004,yc+h*w*.97+.010,z))}hg.push([...a,...b.reverse()])}
 LR('El koruma','Body_Petrol',loft(hg),{d:'x+',k:33,m:'PP',s:'4 mm enjeksiyon'});
 LR('El koruma braketi','Plastic_Black',tube([[bx-.004,by+.052,.160],[bx+.030,by+.050,.178],[end.x+.105,st.y-.022,.212],[end.x+.128,st.y-.006,.240]],.006,12,8),{d:'x+',k:32.5,m:'A60',s:'Ø12'});}
/* on fren */
A('Ön fren','z-',{k:4});
brake(FA,3.35,.110,-.062,-1,'Ø27',1);
P('Ön fren hortumu','Rubber',tube([[.616,.326,-.094],F(.06,-.062,-.118).toArray(),F(.12,-.040,-.130).toArray(),F(.20,-.004,-.1355).toArray(),F(.36,-.010,-.142).toArray(),F(.50,.0,-.143).toArray(),F(.61,.018,-.139).toArray(),F(.662,.043,-.100).toArray(),F(.71,.047,-.045).toArray(),[.42,1.02,.0],[Pp.x+.10,Pp.y-.06,Pp.z-.12],[Pp.x+.05,Pp.y+.005,Pp.z-.045]],.0038,40,6),{d:'z-',k:20,m:'EPDM',s:'DOT 4, 1050 mm',t:'Satın alma'});
P('Hortum tutucu','Steel_Brushed',box(F(.20,-.004,-.1345).toArray(),[.018,.012,.012],.002),{d:'x+',k:21,m:'X5',s:'Çatala bağlı'});
P('Ön fren ana merkezi','Engine_Dark',[cyl(at(.177),at(.203),.0165,14),box([Pp.x+.030,Pp.y+.004,Pp.z-.012],[.034,.018,.058],.004)],{d:'y+',k:22,m:'ALD',s:'Piston Ø12,7',t:'Satın alma'});
P('Ana merkez pistonu','Chrome',cyl([Pp.x+.032,Pp.y+.003,Pp.z-.04],[Pp.x+.032,Pp.y+.003,Pp.z+.022],.00635,12),{d:[1,.2,1],k:23,m:'A60',s:'Ø12,7, keçeli',t:'Satın alma',int:1});
P('Fren hidroliği haznesi','Plastic_Black',box([Pp.x+.030,Pp.y+.024,Pp.z-.012],[.038,.020,.054],.004),{d:'y+',k:23,m:'PA',s:'25 ml',w:.002,t:'Satın alma'});
P('Hazne kapağı','Brake_Fluid_Cap',box([Pp.x+.030,Pp.y+.0375,Pp.z-.012],[.042,.006,.058],.002),{d:'y+',k:24,m:'ALD',s:'Diyaframlı',t:'Satın alma'});
P('Fren kolu','Alu_Cast',lev(),{d:'x+',k:25,m:'A75',s:'Dövme, ayarlı'});
P('Fren müşürü','Plastic_Black',box([Pp.x+.030,Pp.y-.010,Pp.z+.012],[.016,.010,.018],.002),{d:'y-',k:26,m:'ELK',s:'Mikro anahtar',t:'Satın alma',kg:.015});
P('Tekerlek hız sensörü','Plastic_Black',box(F(.060,-.0375,.086).toArray(),[.018,.030,.012],.002),{d:'x+',k:30,m:'ELK',s:'Hall etkili',t:'Satın alma',kg:.03});
wheel('Ön teker',FA,.347,.042,.272,44,true);
}
/* ---------------- fren kaliperi ---------------- */
function brake(Cn,ang,r,z,s,pist,front){const M=g=>{if(s>0)g.rotateY(PI);g.rotateZ(ang-PI/2);return g.translate(Cn.x+Math.cos(ang)*r,Cn.y+Math.sin(ang)*r,z)};const dz=s>0?'z+':'z-',di=s>0?'z-':'z+',rad=[Math.cos(ang),Math.sin(ang),0];
 const pc=front?[-.022,.022]:[0],pr=front?.0135:.017;
 P('Kaliper gövdesi','Engine_Dark',[plate(round([[-.05,-.022],[.05,-.022],[.056,0],[.035,.026],[-.035,.026],[-.056,0]],.012),-.030,-.0165,.0025,[]),plate(round([[-.042,-.02],[.042,-.02],[.03,.024],[-.03,.024]],.01),.0115,.020,.002),box([0,.0215,0],[.066,.009,.044],.002)].map(M),{d:rad,k:3,m:'ALD',s:front?'2 pistonlu, yüzer':'Tek pistonlu, yüzer',t:'Satın alma'});
 P('Kaliper pistonu','Chrome',pc.map(x=>M(cyl([x,0,-.022],[x,0,-.0095],pr,18))),{d:di,k:5,m:'X30',s:`${pist}×12,5`,t:'Satın alma',int:1});
 P('Piston keçesi','Rubber',pc.map(x=>M(ring([x,0,-.0165],Z,pr,pr+.0018,.002,18,.0003))),{d:di,k:4,m:'EPDM',s:pist,t:'Standart',int:1});
 P('Fren balatası, iç','Friction',[M(plate(round([[-.038,-.017],[.038,-.017],[.034,.017],[-.034,.017]],.006),-.0072,-.0025,.0004)),M(plate(round([[-.042,-.019],[.042,-.019],[.036,.019],[-.036,.019]],.006),-.0094,-.0072,.0003))],{d:di,k:6,m:'FR',s:'Sinter, 6,9 mm',t:'Satın alma'});
 P('Fren balatası, dış','Friction',[M(plate(round([[-.038,-.017],[.038,-.017],[.034,.017],[-.034,.017]],.006),.0025,.0072,.0004)),M(plate(round([[-.042,-.019],[.042,-.019],[.036,.019],[-.036,.019]],.006),.0072,.0094,.0003))],{d:di,k:6.5,m:'FR',s:'Sinter, 6,9 mm',t:'Satın alma'});
 P('Balata pimi','Steel_Brushed',M(cyl([0,.0165,-.032],[0,.0165,.021],.0025,8)),{d:dz,k:7,m:'X5',s:'Ø5×53',t:'Satın alma'});
 const win=round([[-.040,-.017],[.040,-.017],[.036,-.001],[-.036,-.001]],.003);
 if(front)P('Kaliper kızak braketi','Steel_Brushed',M(plate(round([[-.064,-.022],[-.064,-.036],[-.054,-.046],[.048,-.046],[.060,-.038],[.064,-.022],[.064,-.006],[.055,.004],[-.055,.004],[-.064,-.006]],.004),-.0178,-.0098,.0008,[win])),{d:null,m:'C42',s:'8 mm, M8 dişli'});
 else{const ear=[-.030,-.066],cc=(x,y,r)=>circ(x,y,r,20);P('Kaliper kızak braketi','Steel_Brushed',M(plate(hull([...cc(0,-r,.021),...cc(ear[0],ear[1],.013),...cc(-.056,-.008,.008),...cc(.056,-.008,.008)]),-.0180,-.0112,.0008,[win,cc(0,-r,.0102),cc(ear[0],ear[1],.0045)])),{d:null,m:'C42',s:'6,8 mm, aksa ve salıncağa bağlı'});}
 P('Kızak pimi','Chrome',[-.056,.056].map(x=>M(cyl([x,-.008,-.034],[x,-.008,-.0105],.004,10))),{d:dz,k:8,m:'C42',s:'Ø8×24',t:'Satın alma'});
 P('Hava alma vidası','Copper',M(cyl([.028,.024,-.022],[.036,.036,-.022],.0035,6)),{d:rad,k:9,m:'CUZ',s:'M8×1,25',t:'Standart'});
 {const p=M(new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(front?[-.02,.0,-.0305,-.030,-.035,-.0285,.030,-.035,-.0285]:[-.02,.0,-.0305,-.030,-.066,-.0112,-.030,-.066,-.0112],3))).attributes.position;const g=i=>[p.getX(i),p.getY(i),p.getZ(i)];const zd=[0,0,Math.sign(g(0)[2]-z)];
 P('Rakor (banjo) cıvatası','Copper',[cyl(g(0),[g(0)[0],g(0)[1],g(0)[2]+zd[2]*.012],.0055,6),ring(g(0),zd,.0056,.0085,.007,14)],{d:zd,k:10,m:'CUZ',s:'M10×1,25',t:'Standart'});
 BOLT('M8×20',(front?[1,2]:[1]).map(i=>[[g(i)[0],g(i)[1],g(i)[2]],front?zd:[0,0,-zd[2]]]),{n:'Kaliper bağlama cıvatası',k:11});}
}
/* ---------------- teker ---------------- */
export function wheel(name,Cn,R,hw,rimR,nk,fr){
A(name,fr?'x+':null,{k:fr?6:0});const o=[Cn.x,Cn.y,0],kh=fr?.011:.014,Rc=R-kh,crown=z=>Rc-(Rc-rimR)*.42*Math.abs(z/hw)**2.6;
const pr=[];for(let i=0;i<=10;i++){const z=-hw*.98+i/10*hw*1.96;pr.push([crown(z),z])}const inn=pr.slice().reverse().map(([r,z])=>[r-.007,z*.9]);
const prof=[[rimR+.006,-hw*.70],[rimR+.022,-hw*.93],...pr,[rimR+.022,hw*.93],[rimR+.006,hw*.70],[rimR+.006,hw*.56],[rimR+.022,hw*.80],...inn,[rimR+.022,-hw*.80],[rimR+.006,-hw*.56],[rimR+.006,-hw*.70]];
const ty=[turned(o,Z,prof,56)];
const knob=(a,z,w,l,h,tilt=0)=>{const r=crown(z),n=Math.atan2(crown(z+.004)-crown(z-.004),.008),g=new T.BoxGeometry(l,h+.006,w);const p=g.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)>0){p.setX(i,p.getX(i)*.86);p.setZ(i,p.getZ(i)*.88)}g.setIndex([...g.index.array].filter((_,i)=>(i/6|0)!==3));g.deleteAttribute('uv');g.deleteAttribute('normal');g.rotateY(tilt);g.rotateX(-n);g.translate(0,r+h/2-.003,z);g.rotateZ(a);ty.push(g.translate(Cn.x,Cn.y,0))};
for(let i=0;i<nk;i++){const a=i/nk*2*PI,s=2*PI*R/nk;if(i%2){knob(a,-hw*.2,hw*.34,s*.62,kh,.12);knob(a,hw*.2,hw*.34,s*.62,kh,-.12);for(const q of[-1,1])knob(a,q*hw*.84,hw*.2,s*.8,kh*.9)}else{knob(a,0,hw*.42,s*.55,kh);knob(a,hw*.52,hw*.26,s*.7,kh,-.2);knob(a,-hw*.52,hw*.26,s*.7,kh,.2)}}
const a0=fr?'z-':'z+',ds=fr?-1:1; // disk tarafi
P('Göbek','Alu_Cast',(()=>{const hr=fr?.026:.034,fl=fr?.036:.046,hz=fr?.034:.040,b=fr?.0145:.0165;return[turned(o,Z,[[b,-hz-.012],[hr*.85,-hz-.012],[hr*.88,-hz-.004],[fl,-hz-.003],[fl,-hz+.004],[hr,-hz+.01],[hr*.85,0],[hr,hz-.01],[fl,hz-.004],[fl,hz+.003],[hr*.88,hz+.004],[hr*.85,hz+.012],[b,hz+.012],[b,-hz-.012]],32),...(fr?[ring([Cn.x,Cn.y,-.0588],Z,.0157,.0400,.0230,32)]:[ring([Cn.x,Cn.y,.0430],Z,.0178,.0400,.0258,32),ring([Cn.x,Cn.y,-.0708],Z,.0178,.0490,.0280,32)])]})(),{d:null,m:'A60',s:`CNC, ${fr?36:32} delik`});
P('Dış lastik','Rubber',ty,{d:fr?'z+':'z-',k:20,m:'NR',s:fr?'3.00-21 51P':'120/80-18 62P',t:'Satın alma',kg:fr?3.4:4.9});
P('İç lastik','Seat_Vinyl',new T.TorusGeometry((rimR+Rc)/2+.004,(Rc-rimR)*.36,10,48).deleteAttribute('uv').deleteAttribute('normal').translate(...o),{d:fr?'z+':'z-',k:19,m:'NR',s:fr?'3.00-21, TR4':'120/80-18, TR4',t:'Satın alma',kg:fr?.65:.85,int:1});
P('Jant bandı','Rubber',ring([Cn.x,Cn.y,-.011],Z,rimR-.0035,rimR-.0015,.022,48,.0003),{d:fr?'z+':'z-',k:18,m:'NR',s:'22 mm',t:'Satın alma',int:1});
const w=hw*.72;P('Jant çemberi','Rim_Black',turned(o,Z,[[rimR+.008,-w],[rimR+.009,-w+.004],[rimR-.004,-w+.007],[rimR-.012,-w*.5],[rimR-.016,0],[rimR-.012,w*.5],[rimR-.004,w-.007],[rimR+.009,w-.004],[rimR+.008,w],[rimR-.008,w-.001],[rimR-.024,w*.45],[rimR-.027,0],[rimR-.024,-w*.45],[rimR-.008,-w+.001],[rimR+.008,-w]],56),{d:fr?'z+':'z-',k:17,m:'A60',s:fr?'1.60×21':'2.15×18',t:'Satın alma',kg:fr?1.35:1.6});
{const ns=fr?36:32,fl=fr?.036:.046,hz=fr?.034:.040,mk=(q0)=>{};const S1=[],S2=[],N=[],dN=[],dS=[];let g1,g2,gn;
 const len=(s,q)=>{};
 for(let i=0;i<ns;i++){const s=i%2?1:-1,q=(i>>1)%2?1:-1,a=i/ns*2*PI,b=a+q*.95;const p1=V(Cn.x+Math.cos(b)*(fl-.004),Cn.y+Math.sin(b)*(fl-.004),s*hz),p2=V(Cn.x+Math.cos(a)*(rimR-.020),Cn.y+Math.sin(a)*(rimR-.020),s*.006),dd=p2.clone().sub(p1),L=dd.length();dd.normalize();
  g1??=[cyl(O,[0,L,0],.0016,5,.0001),cyl(O,[0,.003,0],.0030,6,.0005)];gn??=cyl(O,[0,.016,0],.0031,6,.0005);S1.push(onDir(p1,dd));dS.push([Math.cos(a),Math.sin(a),0]);N.push(onDir(p2.clone().addScaledVector(dd,-.011),dd));dN.push([Math.cos(a),Math.sin(a),0])}
 P('Jant teli','Spoke',g1,{at:S1,d:dS,k:12,m:'X5',s:fr?'Ø3,2×230 mm':'Ø3,5×190 mm',t:'Satın alma'});
 P('Jant teli nipeli','Copper',gn,{at:N,d:dN,k:13,m:'CUZ',s:'M3,5×16',t:'Satın alma'});}
P('Sibop','Rubber',[cyl([Cn.x+rimR-.018,Cn.y,0],[Cn.x+rimR-.058,Cn.y,0],.003,8,.001)],{d:fr?'z+':'z-',k:16,m:'CUZ',s:'TR4, kapaklı',t:'Satın alma'});
const hz=fr?.046:.052,br=fr?.010:.0100;
BRG(fr?'6202-2RS':'6203-2RS',br*(fr?.75:.85),fr?.0145:.0165,.012,[[[o[0],o[1],hz-.008],Z],[[o[0],o[1],-hz+.008],Zn]],{n:'Teker rulmanı',int:1});
P('Rulman ara burcu','Steel_Brushed',ring([o[0],o[1],-hz+.0145],Z,.0078,.0110,2*hz-.029,16),{d:'x+',m:'A60',s:`${((2*hz-.029)*1e3).toFixed(0)} mm`,int:1});
SEAL(.0105,fr?.0145:.0165,.005,[[[o[0],o[1],hz-.0005],Z],[[o[0],o[1],-hz+.0005],Zn]],{n:'Göbek keçesi'});
P('Aks burcu','Alu_Cast',ring(O,Y,.0101,.0145,fr?.027:.029,16),{at:[onDir([o[0],o[1],hz+.002],Z),onDir([o[0],o[1],-hz-.002],Zn)],d:['z+','z-'],k:9,m:'A60',s:'Ø20 iç'});
// disk
const dz=fr?-.062:.072,DR=fr?.128:.11,ri=fr?.088:.074,n=fr?10:9;{const out=Array.from({length:n*8},(_,i)=>{const a=i/(n*8)*2*PI,r=DR-.006*(.5+.5*Math.cos(a*n));return[Cn.x+Math.cos(a)*r,Cn.y+Math.sin(a)*r]}),H=[[Cn.x,Cn.y,ri+.0046]];for(let i=0;i<n;i++)for(const [k,off] of[[.90,0],[.80,.35]]){const a=(i+.5+off)/n*2*PI;H.push(circ(Cn.x+Math.cos(a)*DR*k,Cn.y+Math.sin(a)*DR*k,.0036,6))}
 P('Fren diski','Steel_Brushed',plate(out,dz-.002,dz+.002,.0004,H,12),{d:a0,k:10,m:'X30',s:`Ø${(DR*2e3).toFixed(0)}×4, dalga`});
 const st=[];for(let i=0;i<6;i++){const a=i/6*2*PI;st.push([.030,a-.52],[.036,a-.2],[ri+.004,a-.13],[ri+.004,a+.13],[.036,a+.2])}
 P('Disk göbeği (flanş)','Rim_Black',plate(st.map(([r,a])=>[Cn.x+Math.cos(a)*r,Cn.y+Math.sin(a)*r]),dz-.003,dz+.003,.0008,[[Cn.x,Cn.y,fr?.0235:.0245]]),{d:a0,k:9.5,m:'A60',s:'6 kollu'});
 P('Yüzer disk pimi','Steel_Brushed',cyl([ri+.0045,0,-.004],[ri+.0045,0,.004],.006,8,.001),{at:Array.from({length:6},(_,i)=>new T.Matrix4().makeRotationZ(i*PI/3).setPosition(Cn.x,Cn.y,dz)),d:a0,k:11,m:'X5',s:'Ø12×8',t:'Satın alma'});
 BOLT('M6×20',Array.from({length:6},(_,i)=>{const a=i*PI/3+PI/6*0;return[[Cn.x+Math.cos(a)*.0335,Cn.y+Math.sin(a)*.0335,dz+ds*.0032],[0,0,ds]]}),{n:'Disk cıvatası',soc:1,k:12});}
P('Aks mili','Chrome',[cyl([o[0],o[1],fr?-.125:-.128],[o[0],o[1],fr?.125:.132],.0100,18),turned([o[0],o[1],fr?.121:.1205],Z,[[0,0],[.015,0],[.015,.007],[.013,.009],[0,.009]],6)],{d:'z+',k:30,m:'C42',s:fr?'Ø20×250, sert krom':'Ø20×260, sert krom'});
NUT(18,[[[o[0],o[1],fr?-.1205:-.1205],Zn]],{n:'Aks somunu',k:31});
}
/* ---------------- arka ---------------- */
export function rear(){
S('Arka süspansiyon','x-',0);
A('Salıncak',null);
{const tab=stations([[-.17,.40,.024,.012],[-.24,.398,.028,.012],[-.36,.390,.032,.0145],[-.52,.365,.0295,.0130],[-.66,.338,.0235,.0118],[-.78,.318,.021,.0105]],14);
 P('Salıncak (kaynaklı)','Alu_Cast',[...[.102,-.102].map(z=>loft(tab.map(([x,y,h,w])=>round([[-w,-h],[w,-h],[w,h],[-w,h]],.007,2).map(([a,q])=>V(x,y+q,z+a))))),box([-.330,.386,0],[.05,.036,.190],.008,[0,0,.15]),ring([-.17,.40,.088],Z,.0200,.030,.036,24),ring([-.17,.40,-.124],Z,.0200,.030,.036,24),ring([-.280,.365,-.0155],Z,.0071,.0155,.031,20),plate(hull([...circ(-.280,.365,.0140,16),...circ(-.322,.383,.0165,16)]),-.0125,.0125,.001,[[-.280,.365,.0071]]),...[.102,-.102].map(z=>box([-.770,.3195,z],[.018,.037,.018],.002,[0,0,.17])),cyl([-.683,.340,.0908],[-.683,.340,.1055],.009,14,.0003)],{d:null,m:'A60',s:'64×29 kutu profil, 4 mm, mafsal kulaklı',w:.004});
 P('Salıncak pivot mili','Chrome',cyl([-.17,.40,-.145],[-.17,.40,.145],.0110,18),{d:'z-',m:'C42',s:'Ø22×290, M22×1,5 uç'});
 P('Pivot iğneli rulman','Gear_Steel',[ring(O,Y,.0166,.0200,.022,20),...Array.from({length:16},(_,i)=>{const a=i/16*2*PI;return cyl([Math.cos(a)*.0152,.002,Math.sin(a)*.0152],[Math.cos(a)*.0152,.020,Math.sin(a)*.0152],.0013,5,.0002)})],{at:[onDir([-.17,.40,.095],Z),onDir([-.17,.40,-.095],Zn)],d:['z+','z-'],m:'C100',s:'NK 28×40×22',t:'Standart',int:1});
 P('Pivot iç burcu','Chrome',ring(O,Y,.0111,.0138,.0665,16),{at:[onDir([-.17,.40,.0605],Z),onDir([-.17,.40,-.0605],Zn)],d:['z+','z-'],m:'C16',s:'Ø27,6×22,2×66,5',int:1});
 P('Pivot ara bileziği','Steel_Brushed',ring(O,Y,.0139,.0165,.0265,16),{at:[onDir([-.17,.40,.0605],Z),onDir([-.17,.40,-.0605],Zn)],d:['z+','z-'],m:'C42',s:'Ø33×27,8×26,5'});
 NUT(22,[[[-.17,.40,.1275],Z],[[-.17,.40,-.1275],Zn]],{n:'Pivot somunu'});
 LR('Zincir ayar plakası','Engine_Dark',plate(round([[-.75,.303],[-.69,.313],[-.69,.350],[-.75,.341]],.004),.1135,.1185,.001,[[-.72,.325,.0102]]),{d:'z+',m:'A60',s:'Bölüntülü'});
 BOLT('M8×45',[.102,-.102].map(z=>[[-.782,.318,z],[-1,.17,0]]),{n:'Zincir ayar cıvatası'});
 P('Zincir kızağı','Plastic_Black',loft([-.235,-.28,-.34,-.40].map(x=>{const y=.40-(-.17-x)*.055+.0332;return[V(x,y+.004,-.084),V(x,y+.004,-.120),V(x,y-.018,-.121),V(x,y-.018,-.118),V(x,y,-.117),V(x,y,-.084)]})),{d:'y+',m:'PA',s:'Aşınma parçası'});
 P('Zincir muhafazası','Plastic_Black',loft(stations([[-.37,.462,.012],[-.46,.464,.016],[-.58,.462,.016],[-.70,.448,.010]],12).map(([x,y,h])=>[V(x,y,-.060),V(x,y+.004,-.088),V(x,y-h,-.092),V(x,y-h,-.0885),V(x,y,-.0855),V(x,y-.004,-.060)])),{d:'y+',m:'PP',s:'3 mm'});
 P('Muhafaza ayağı','Plastic_Black',[box([-.42,.419,-.0854],[.02,.086,.004],.001),box([-.60,.397,-.0854],[.018,.112,.004],.001)],{d:'z-',m:'PP',s:'3 mm'});
 P('Zincir kılavuzu','Plastic_Black',[box([-.565,.262,-.074],[.075,.05,.034],.006,[0,0,.18])],{d:'y-',m:'PA',s:'Arka alt'});
 P('Kılavuz braketi','Engine_Dark',[box([-.545,.297,-.0960],[.02,.068,.006],.001),box([-.545,.3312,-.102],[.024,.004,.024],.001,[0,0,.18])],{d:'y-',m:'A60',s:'6 mm, kaynaklı'});
 BOLT('M6×16',[[[-.42,.386,-.0834],Z],[[-.60,.352,-.0834],Z],[[-.545,.3290,-.106],[0,-1,0]]],{n:'Muhafaza ve kılavuz cıvatası'});}
A('Amortisör','y+',{k:1});
{const a=V(-.085,.715),b=V(-.205,.385),d=b.clone().sub(a),L=d.length();d.normalize();const at=t=>a.clone().addScaledVector(d,t),dn=d.toArray(),dp=d.clone().negate().toArray();
 P('Amortisör gövdesi','Alu_Cast',[ring(at(.022),d,.0205,.0235,.150,22),ring([a.x,a.y,-.026],Z,.0095,.018,.052,18),cyl(at(.014),at(.026),.022,18)],{d:null,m:'A60',s:'Ø47×150'});
 P('Amortisör mili','Chrome',cyl(at(.095),at(L-.022),.0080,14),{d:dn,m:'C42',s:'Ø16, sert krom'});
 P('Amortisör pistonu','Copper',ring(at(.090),d,.0082,.0203,.014,20),{d:dn,k:1.5,m:'A60',s:'Ø41, PTFE halkalı',int:1});
 P('Mil yağ keçesi','Rubber',ring(at(.165),d,.0081,.0203,.007,18),{d:dn,k:1.2,m:'NBR',s:'16×41×7',t:'Standart',int:1});
 P('Çarpma takozu','Rubber',turned(at(.180),d,[[.0085,0],[.015,0],[.017,.012],[.014,.02],[.016,.03],[.012,.040],[.0085,.040],[.0085,0]],16),{d:dn,k:1.8,m:'PU',s:'40 mm',t:'Satın alma',kg:.03});
 P('Ana yay','Body_Bone',spring(at(.066),at(L-.052),.0320,.0070,10.5,7,11),{d:dn,k:5,m:'SPR',s:'k = 160 N/mm, tel Ø14, 9 aktif sarım',t:'Satın alma'});
 P('Yay ayar somunu','Engine_Dark',ring(O,Y,.0237,.0390,.006,24),{at:[onDir(at(.052),d),onDir(at(.0585),d)],d:dp,k:6,m:'A60',s:'M47×1,5'});
 P('Alt yay tablası','Engine_Dark',ring(at(L-.0515),d,.0082,.0390,.006,22),{d:dn,k:6,m:'A60',s:'Ø78'});
 P('Alt çatal bağlantı','Alu_Cast',[cyl(at(L-.045),at(L-.018),.014,16),...[-.0155,.0105].map(z=>ring([b.x,b.y,z],Z,.0052,.014,.005,16)),box([b.x-d.x*.012,b.y-d.y*.012,0],[.020,.014,.031],.002,[0,0,-.37])],{d:dn,k:7,m:'A60',s:'M14 bağlantı'});
 P('Gaz haznesi','Fork_Amber',cyl([-.025,.634,.062],[-.105,.674,.062],.019,18,.003),{d:'z+',m:'A60',s:'N2, 10 bar',w:.004,t:'Satın alma'});
 P('Hazne hortumu','Rubber',tube([[-.108,.676,.062],[-.125,.695,.055],[-.112,.712,.03],[-.10,.70,.018]],.005,8,8),{d:'z+',m:'EPDM',s:'Çelik örgülü',t:'Satın alma'});
 BOLT('M10×70',[[[a.x,a.y,.0345],Z]],{n:'Amortisör üst cıvatası'});NUT(10,[[[a.x,a.y,-.0345],Zn]],{n:'Amortisör üst somunu'});}
A('Kol mekanizması','y-',{k:2});
{const S=[-.205,.385],K=[-.250,.300],Pv=[-.280,.365],ro=hull([...circ(...S,.0145,20),...circ(...K,.0140,20),...circ(...Pv,.0150,20)]);
 P('Külbütör kolu (rocker)','Alu_Cast',[plate(ro,.0165,.0265,.001,[[...S,.0052],[...K,.0052],[...Pv,.0052]]),plate(ro,-.0265,-.0165,.001,[[...S,.0052],[...K,.0052],[...Pv,.0052]]),cyl([-.2425,.350,-.0175],[-.2425,.350,.0175],.0095,16,.0004)],{d:null,m:'A75',s:'3 mafsallı, bkz. kinematik raporu'});
 P('Bağlantı kolu (dogbone)','Alu_Cast',[box([-.210,.300,0],[.056,.018,.020],.003),ring([K[0],K[1],-.012],Z,.0072,.014,.024,16),ring([-.17,.30,-.014],Z,.0125,.018,.028,16)],{d:'y-',m:'A75',s:'Merkezler arası 80 mm'});
 P('Mekanizma iğneli rulmanı','Gear_Steel',ring(O,Z,.0053,.0071,.022,16),{at:[Tm(K[0],K[1],-.011),Tm(Pv[0],Pv[1],-.011)],d:'z+',m:'C100',s:'HK 10×14×22',t:'Standart',int:1});
 BOLT('M10×60',[S,K,Pv].map(p=>[[...p,.0272],Z]),{n:'Mekanizma cıvatası'});NUT(10,[S,K,Pv].map(p=>[[...p,-.0272],Zn]),{n:'Mekanizma somunu'});}
A('Arka fren','z+',{k:3});
brake(RA,1.25,.092,.072,1,'Ø34',0);
P('Arka fren hortumu','Rubber',tube([[-.69,.412,.106],[-.56,.425,.122],[-.35,.436,.122],[-.22,.46,.118],[-.115,.46,.118],[-.102,.40,.118]],.0036,22,6),{d:'y+',k:20,m:'EPDM',s:'DOT 4, 620 mm',t:'Satın alma'});
P('Arka fren ana merkezi','Engine_Dark',[cyl([-.105,.345,.118],[-.102,.40,.118],.011,14),box([-.10,.385,.110],[.024,.034,.012],.002)],{d:'z+',k:21,m:'ALD',s:'Piston Ø12,7',t:'Satın alma'});
P('Arka fren haznesi','Plate_White',body([[-.02,-.014,.014,.013,3],[.02,-.014,.014,.013,3]],4,14).rotateZ(PI/2).translate(-.115,.60,.1225),{d:'y+',k:22,m:'PE',s:'20 ml',w:.0015,t:'Satın alma'});
P('Hazne kapağı, arka','Plastic_Black',cyl([-.115,.62,.1225],[-.115,.630,.1225],.0145,16),{d:'y+',k:23,m:'PA',s:'Ø29',t:'Satın alma'});
P('Hazne hortumu, arka','Rubber',tube([[-.115,.58,.1225],[-.127,.52,.107],[-.105,.42,.122]],.0042,8,6),{d:'x+',k:24,m:'EPDM',s:'Ø8,4',t:'Satın alma'});
P('Fren pedalı','Alu_Cast',[tube([[-.115,.300,.118],[-.05,.262,.128],[.03,.262,.132],[.075,.297,.130]],.0082,14,8),ring([-.115,.300,.108],Z,.006,.013,.020,14)],{d:'x+',k:25,m:'A75',s:'Dövme'});
P('Pedal pabucu','Steel_Brushed',box([.083,.302,.130],[.035,.008,.036],.001),{d:'x+',k:26,m:'X5',s:'Dişli, katlanır uç'});
P('Pedal yayı','Steel_Brushed',spring([-.115,.300,.129],[-.115,.300,.137],.009,.0012,3),{d:'z+',k:27,m:'SPR',s:'Tel Ø2,4',t:'Satın alma'});
P('İtme çubuğu','Steel_Brushed',cyl([-.108,.305,.118],[-.105,.347,.118],.003,8),{d:'x-',k:28,m:'B88',s:'M6, çatallı',t:'Satın alma'});
BOLT('M8×30',[[[-.115,.300,.139],Z]],{n:'Pedal pivot cıvatası',k:29});
S('Arka teker ve tahrik','x-',1);
wheel('Arka teker',RA,.325,.058,.235,38,false);
A('Zincir ve dişliler','z-',{k:1});
{const S1=V(CO.x,CO.y),S2=RA,zc=-.074,p0=.015875,r1=p0/2/Math.sin(PI/14),r2=p0/2/Math.sin(PI/40);
 const spr=(c,r,n,holes)=>{const o=[];for(let i=0;i<n;i++)for(const [f,k] of[[0,-.0045],[.22,-.002],[.42,.0052],[.58,.0052],[.78,-.002]]){const a=(i+f)/n*2*PI;o.push([c.x+Math.cos(a)*(r+k),c.y+Math.sin(a)*(r+k)])}return plate(o,zc-.003,zc+.003,.0006,holes)};
 P('Ön dişli','Steel_Brushed',spr(S1,r1,14,[[S1.x,S1.y,.0118]]),{d:[1,0,0],m:'C16',s:'Z14, 520 adım'});
 P('Ön dişli tespit plakası','Steel_Brushed',plate(round([[S1.x-.02,S1.y-.012],[S1.x+.02,S1.y-.012],[S1.x+.02,S1.y+.012],[S1.x-.02,S1.y+.012]],.006),zc-.0052,zc-.0034,.0003,[[S1.x,S1.y,.010]]),{d:'z-',m:'S355',s:'1,8 mm'});
 BOLT('M6×16',[-.0145,.0145].map(x=>[[S1.x+x,S1.y,zc-.0053],Zn]),{n:'Ön dişli cıvatası'});
 const hs=[[S2.x,S2.y,.0245]];for(let i=0;i<6;i++){const a=i/6*2*PI,q=[];for(let j=0;j<=5;j++)q.push([S2.x+Math.cos(a-.36+j*.144)*.083,S2.y+Math.sin(a-.36+j*.144)*.083]);for(let j=0;j<=3;j++)q.push([S2.x+Math.cos(a+.26-j*.173)*.056,S2.y+Math.sin(a+.26-j*.173)*.056]);hs.push(q)}
 P('Arka dişli','Steel_Brushed',spr(S2,r2,40,hs),{d:null,m:'C42',s:'Z40, 520 adım'});
 BOLT('M8×25',Array.from({length:6},(_,i)=>{const a=(i+.5)/6*2*PI;return[[S2.x+Math.cos(a)*.040,S2.y+Math.sin(a)*.040,zc-.0033],Zn]}),{n:'Arka dişli cıvatası',soc:1});
 const D=S2.clone().sub(S1),L=D.length(),th=Math.atan2(D.y,D.x),be=Math.acos((r1-r2)/L),pt=(c,r,a)=>V(c.x+Math.cos(a)*r,c.y+Math.sin(a)*r),path=[];const a1=th+be,a2=th-be+2*PI;for(let i=0;i<=40;i++)path.push(pt(S1,r1,lerp(a1,a2,i/40)));for(let i=0;i<=80;i++)path.push(pt(S2,r2,lerp(th-be,th+be,i/80)));path.push(path[0].clone());
 const cum=[0];for(let i=1;i<path.length;i++)cum.push(cum[i-1]+path[i].distanceTo(path[i-1]));const TL=cum.at(-1),n=Math.round(TL/p0/2)*2,at=s=>{s=(s%TL+TL)%TL;let i=1;while(cum[i]<s)i++;return path[i-1].clone().lerp(path[i],(s-cum[i-1])/(cum[i]-cum[i-1]))};
 const lk=(z)=>{const o=[];for(let i=0;i<=2;i++){const a=PI/2+i/2*PI;o.push([Math.cos(a)*.0068-p0/2,Math.sin(a)*.0068])}for(let i=0;i<=2;i++){const a=-PI/2+i/2*PI;o.push([Math.cos(a)*.0068+p0/2,Math.sin(a)*.0068])}return plate(o,z-.0009,z+.0009,0)};
 const In=[],Ou=[],Ro=[];for(let i=0;i<n;i++){const a=at(i*TL/n),b=at((i+1)*TL/n),q=a.clone().add(b).multiplyScalar(.5);(i%2?Ou:In).push(new T.Matrix4().makeRotationZ(Math.atan2(b.y-a.y,b.x-a.x)).setPosition(q.x,q.y,zc));Ro.push(Tm(a.x,a.y,zc))}
 P('Zincir iç baklası','Chain_Steel',[lk(.0048),lk(-.0048)],{at:In,d:'z-',k:10,m:'C42',s:`520, ${n} baklanın ${n/2}'i`,t:'Satın alma'});
 P('Zincir makarası','Chain_Steel',new T.CylinderGeometry(.0051,.0051,.0076,8).deleteAttribute('uv').deleteAttribute('normal').rotateX(PI/2),{at:Ro,d:'z-',k:11,m:'C16',s:'Ø10,2',t:'Satın alma'});
 P('Zincir pimi','Steel_Brushed',new T.CylinderGeometry(.0026,.0026,.0168,6).deleteAttribute('uv').deleteAttribute('normal').rotateX(PI/2),{at:Ro,d:'z-',k:12,m:'C16',s:'Ø5,2, X-ring',t:'Satın alma'});
 P('Zincir dış baklası','Chain_Steel',[lk(.0070),lk(-.0070)],{at:Ou,d:'z-',k:13,m:'C42',s:`520, ${n} baklanın ${n/2}'i`,t:'Satın alma'});
 P('Ön dişli kapağı','Plastic_Black',plate(round([[-.048,.458],[-.115,.452],[-.1345,.405],[-.1345,.345],[-.045,.335]],.016),-.0965,-.0925,.001,[circ(-.075,.40,.010,10),circ(-.105,.41,.007,8)]),{d:'z-',k:20,m:'PA',s:'4 mm'});
 BOLT('M6×30',[[-.060,.446],[-.126,.395],[-.060,.350]].map(([x,y])=>[[x,y,-.0967],Zn]),{n:'Dişli kapak cıvatası',k:21});}
A('Vites pedalı','z-',{k:2});
P('Vites pedalı','Alu_Cast',[tube([[-.085,.305,-.121],[-.02,.300,-.126],[.04,.312,-.130],[.082,.325,-.130]],.0068,12,8),ring([-.085,.305,-.127],Z,.007,.0125,.013,14)],{d:null,m:'A75',s:'Dövme',cut:[cyl([-.085,.305,-.135],[-.085,.305,-.110],.007,16,.0001)]});
P('Vites pedal pabucu','Rubber',cyl([.084,.326,-.124],[.084,.326,-.158],.0085,12),{d:'z-',m:'NR',s:'Ø17×34',t:'Satın alma'});
BOLT('M6×20',[[[-.099,.305,-.1205],[-1,0,0]]],{n:'Pedal sıkma cıvatası',soc:1});
}
