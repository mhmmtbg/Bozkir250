"""Bozkir 250 dayanim analizleri: yuk durumlari, FEA, kiris/analitik kontroller. Cikti: work/analiz.json"""
import json,math,os,sys
import numpy as np
from fea import run,bore
R=[];FE=[]
g=9.81;M_dry=112.;M_wet=M_dry+15;M_rid=100.;W=(M_wet+M_rid)*g;WB=1440.;mu=1.0;hcg=950.
YS={'A60':(240,'6061-T6, Rp0,2 (kaynak bölgesinde 115)'),'A75':(500,'7075-T6'),'ALD':(160,'AlSi9Cu3 döküm'),'S355':(355,'S355'),'C42':(750,'42CrMo4 +QT'),'C16':(850,'16MnCr5 sementasyon, çekirdek'),'CRM':(590,'25CrMo4 +QT (kaynak yanında 400)'),'X5':(210,'X5CrNi18-10'),'TI':(300,'dövme piston alaşımı, 20 °C'),'X30':(600,'X30Cr13'),'S235':(235,'S235'),'GG':(250,'GJL-250, çekme')}
def add(no,ad,yuk,yontem,sig,sinir,hedef,not_='',u=None):
    SF=sinir/sig if sig>0 else 99;R.append(dict(no=no,ad=ad,yuk=yuk,yontem=yontem,sig=round(sig,1),sinir=round(sinir),sf=round(SF,2),hedef=hedef,ok=bool(SF>=hedef),u=None if u is None else round(u,2),not_=not_))
# ---------------- yukler ----------------
P_max=7.0;A_p=math.pi/4*77**2;F_gas=P_max*A_p;n_max=10500;om=n_max*2*math.pi/60;T_eng=23000.
i1=76/25;gir=[15,19,24,28,31,34];T_in=T_eng*i1;T_out1=T_in*48/15;r_fs=35.7;F_ch=T_out1/r_fs
F_ax=5000.  # sicrama: aks dikey
F_br=mu*W;L_f=dict(a=0)
# on catal: tam on fren, tum yuk onde
sn,cs=math.sin(.48),math.cos(.48);Fp=W*sn-F_br*cs;Fa=W*cs+F_br*sn
def cat_M(t,o=0.):
    p=np.array([720,347.])+(o-30)*np.array([cs,sn])+t*np.array([-sn,cs]);r=np.array([720,0.])-p;return r[0]*W-r[1]*(-F_br)  # Nmm, iki bacak toplami
Mc=abs(cat_M(570))/2
# arka mekanizma statigi (referans konum)
O=np.array([-170,400.]);AX=np.array([-720,325.]);Pv=np.array([-280,365.]);S=np.array([-205,385.]);K=np.array([-250,300.]);SF_=np.array([-85,715.]);LF=np.array([-170,300.])
us=(SF_-S)/np.linalg.norm(SF_-S);uk=(LF-K)/np.linalg.norm(LF-K);cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
# bilinmeyen: Fs (kola -us yonunde), Fk (uk yonunde) ; salincak: aks +F_ax, mafsalda -(kol tepkisi)
A=np.array([[cr(S-Pv,-us),cr(K-Pv,uk)],[cr(Pv-O,-us),cr(Pv-O,uk)]]);b=np.array([0,-cr(AX-O,np.array([0,F_ax]))]);Fs,Fk=np.linalg.solve(A,b);Fpv=-us*Fs+uk*Fk
YUK=dict(W=W,F_gas=F_gas,T_in=T_in/1000,T_out1=T_out1/1000,F_zincir=F_ch,F_aks=F_ax,F_fren=F_br,catal_dik=Fp,catal_eksen=Fa,F_amortisor=Fs,F_kol=Fk,F_mafsal=float(np.linalg.norm(Fpv)))
print({k:round(v,1) for k,v in YUK.items()})
B=lambda n:f'work/cad/{n}.brep'
SEC=set();WYON=1
def fe(no,ad,mat,yuk,fix,loads,size,hedef,not_='',pres=(),sinir=None,sembol=''):
    if SEC and no not in SEC:return
    try:
        r=run(no,B(no),mat,fix,loads,size,pres=pres);r.update(ad=ad,yuk=yuk);FE.append(r);lim=sinir or YS[mat][0];add(no,ad,yuk,'FEA',r['vm'],lim,hedef,not_,r['u'])
    except Exception as e:print('FEA HATA',no,repr(e)[:200],flush=True)
def fea_all():
    v3=lambda v,z=0:[float(v[0]),float(v[1]),z]
    fe('701-01','Salıncak','A60','Sıçrama: aksta 5 kN dikey',lambda q:bore(-170,400,20.0)(q),[(lambda q:(q[:,0]<-705)&(q[:,0]>-735)&(abs(np.hypot(q[:,0]+720,q[:,1]-325)-10)<.8),[0,F_ax,0]),(bore(-280,365,7.1),v3(Fpv))],7,1.5,'Kaynak dikişleri 6061 kaynak bölgesi sınırıyla (115 MPa) ayrıca denetlenir.')
    fe('703-01','Külbütör kolu (rocker)','A75','Sıçrama: amortisör ve kol kuvveti',bore(-280,365,5.2),[(bore(-205,385,5.2),v3(-us*Fs)),(bore(-250,300,5.2),v3(uk*Fk))],3.5,1.5)
    fe('703-02','Bağlantı kolu (dogbone)','A75','Sıçrama: kol kuvveti',bore(-170,300,12.5),[(bore(-250,300,7.2),v3(-uk*Fk))],3,1.5)
    pf=np.array([cs,sn,0]);Up=Mc/180;Lo=Up-Fp/2
    fc=lambda t0,t1,z0,s:(lambda q:(np.hypot((q[:,0]-(720-30*cs))*cs+(q[:,1]-(347-30*sn))*sn,q[:,2]-z0)<27.3)&(np.hypot((q[:,0]-(720-30*cs))*cs+(q[:,1]-(347-30*sn))*sn,q[:,2]-z0)>25.0))
    st=lambda q:(np.hypot((q[:,0]-(720-65*cs))*cs+(q[:,1]-(347-65*sn))*sn,q[:,2])<12.9)
    fe('602-01','Alt çatal köprüsü','A75','Tam ön fren',st,[(fc(0,0,z,1),(-pf*Lo).tolist()) for z in(98,-98)],6,1.5)
    fe('602-07','Üst çatal köprüsü','A75','Tam ön fren',st,[(fc(0,0,z,1),(pf*Up).tolist()) for z in(98,-98)],6,1.5)
    fe('105-03','Sürücü ayaklığı','C42','Ayakta iniş: 2 kN dış yarıda',lambda q:abs(np.hypot(q[:,0]+155,q[:,2]-128)-4)<.6,[(lambda q:(q[:,2]>175)&(q[:,1]>329),[0,-2000,0])],3.5,1.5)
    fe('105-01','Ayaklık braketi','S355','Ayakta iniş: 2 kN',lambda q:q[:,2]<61.5,[(lambda q:abs(np.hypot(q[:,0]+155,q[:,2]-128)-4)<.8,[0,-2000,0]),] if False else [(lambda q:q[:,2]>119.5,[0,-2000,0])],4,1.5)
    fe('704-17','Fren pedalı','A75','600 N pedal kuvveti',lambda q:abs(np.hypot(q[:,0]+115,q[:,1]-300)-6)<.5,[(lambda q:q[:,0]>70,[0,-600,0])],3,1.5)
    fe('803-01','Vites pedalı','A75','300 N ayak kuvveti',lambda q:abs(np.hypot(q[:,0]+85,q[:,1]-305)-7)<.5,[(lambda q:q[:,0]>78,[0,-300,0])],3,1.5)
    fe('201-04','Biyel kolu','C42','Yanma basıncı 70 bar (31 kN basma)',None or (lambda q:BIY(q,'big')),[(lambda q:BIY(q,'small'),(-BV*F_gas).tolist())],2.5,1.8)
    fe('201-06','Piston','TI','Yanma basıncı 70 bar',lambda q:PIS(q),[],3.0,1.5,'Isıl gerilme ve 250 °C dayanım düşüşü dahil değil.',pres=[(lambda c,n:(n@UV>.7)&(((c-PP)@UV)>19.0),P_max)])
    fe('604-07','Ön kaliper braketi','C42','Tam ön fren torku',lambda q:QC(q,3.35,.110,(-1,1),30,-35,4.5,720,347),[(lambda q:WIN(q,3.35,.110,720,347),FT(3.35,F_br*347/110))],2.5,1.5)
    # arka fren: agirlik transferiyle 0,35 W
    fe('704-07','Arka kaliper braketi','C42','Arka fren, kilitlenme sınırı',lambda q:abs(np.hypot(q[:,0]+720,q[:,1]-325)-10.2)<.5 ,[(lambda q:WIN(q,1.25,.092,-720,325),FT(1.25,.35*W*325/92))],3,1.5,'Dönme önleyici cıvata yükü aks tarafından tutulduğu kabulüyle ihmal edildi.')
    fe('101-10','Salıncak pivot plakası','S355','Sıçrama: pivot tepkisi',lambda q:(q[:,1]>500)|(q[:,1]<305),[(bore(-170,400,11.1),v3((np.array([0,F_ax])+Fpv)/2))],5,1.5)
    fe('104-01','Karter koruma sacı','A60','3 kN taban darbesi (100×100 mm)',lambda q:SKID(q),[(lambda q:(abs(q[:,0]-60)<50)&(abs(q[:,2])<50)&(q[:,1]<184),[0,3000,0])],9,1.2,'Darbe yükü eşdeğer statik.')
    fe('802-04','Arka dişli','C42','1. vites zincir çekişi',lambda q:HB(q),[(lambda q:(np.hypot(q[:,0]+720,q[:,1]-325)>97)&(q[:,1]>380),[F_ch,0,0])],4,1.5)
    if 0:fe('204-01','Sağ karter gövdesi','ALD','Yanma basıncı, ana yatağa yarı yük',lambda q:ST(q),[(lambda q:(abs(np.hypot(q[:,0]-75,q[:,1]-365)-31)<.5),(-UV*F_gas/2).tolist())],7,1.5,'Sol karter simetrik kabul edildi.')
    fe('603-18','Debriyaj kolu','A75','300 N uçtan kavrama',lambda q:LV(q,-1,0),[(lambda q:LV(q,-1,1),[-300,0,0])],3.5,1.5)
# geometrik yardimcilar
UV=np.array([.16,1,0]);UV/=np.linalg.norm(UV);Vv=np.array([UV[1],-UV[0],0]);C0=np.array([75,365,0.]);t=.62;pin=C0+UV*26.8*math.cos(t)+Vv*26.8*math.sin(t);PP=C0+UV*(26.8*math.cos(t)+math.sqrt(100**2-(26.8*math.sin(t))**2));BV=(PP-pin)/np.linalg.norm(PP-pin)
def BIY(q,w):
    c,r=(pin,18.5) if w=='big' else (PP,9.5);e=q-c;return (abs(np.hypot(e[:,0],e[:,1])-r)<.4)&((e@BV)*(1 if w=='big' else -1)>2)
def PIS(q):e=q-PP;return (abs(np.hypot(e[:,0],e[:,1])-8.5)<.4)&(((e@UV))>1)
def QC(q,ang,r,sg,x,y,rad,cx,cy,mir=1):
    ph=ang-math.pi/2;m=np.zeros(len(q),bool);c=np.array([cx+math.cos(ang)*r*1000,cy+math.sin(ang)*r*1000])
    for s in sg:
        p=c+np.array([s*x*math.cos(ph)-y*math.sin(ph),s*x*math.sin(ph)+y*math.cos(ph)]);m|=np.hypot(q[:,0]-p[0],q[:,1]-p[1])<rad+.6
    return m
def WIN(q,ang,r,cx,cy):
    # balata yuvasinin cikis kenari: balata tepkisi burada tasinir
    ph=ang-math.pi/2;dx=q[:,0]-cx-math.cos(ang)*r*1000;dy=q[:,1]-cy-math.sin(ang)*r*1000;x=dx*math.cos(ph)+dy*math.sin(ph);y=-dx*math.sin(ph)+dy*math.cos(ph);s=1 if WYON>0 else -1
    return (s*x>36.5)&(s*x<41.5)&(y>-15)&(y<0)
def FT(a,F):return [float(math.sin(a)*F),float(-math.cos(a)*F),0.]
def SKID(q):
    m=np.zeros(len(q),bool)
    for x in(170,-50):
        for z in(60,-60):m|=np.hypot(q[:,0]-x,q[:,2]-z)<5
    return m
def HB(q):
    m=np.zeros(len(q),bool)
    for i in range(6):a=(i+.5)*math.pi/3;m|=np.hypot(q[:,0]+720-40*math.cos(a),q[:,1]-325-40*math.sin(a))<5.2
    return m
def ST(q):
    m=np.zeros(len(q),bool)
    for x in(-47,47):
        c=C0+Vv*x;e=q-c;h=e@UV;p=np.hypot(e@Vv,q[:,2]-46);m|=(p<5.4)&(h>45)
    return m
LVP=None
def LV(q,s,tip):
    z=np.abs(q[:,2]);return z<z.min()+9 if not tip else (z>z.max()-60)&(z<z.max()-30)
# ---------------- analitik ----------------
def Zt(D,d):return math.pi/32*(D**4-d**4)/D
def analitik():
    # catal
    for no,ad,D,d_,t0,lim in(('601-02','Çatal iç borusu',41,36,285,590),('601-01','Çatal dış kovanı',51.0,45,555,500)):
        Mb=abs(cat_M(t0))/2;add(no,ad,f'Tam ön fren, bacak başına {Mb/1e6:.2f} kNm','Kiriş',Mb/Zt(D,d_)+Fa/2/(math.pi/4*(D*D-d_*d_)),lim,1.5)
    add('602-02','Direksiyon mili','Tam ön fren, alt rulmanda eğilme','Kiriş',abs(Fp)*30/Zt(24.6,0)+0,590,1.5,'Moment rulman çifti ile şasiye geçer; mil yalnız köprü ofsetini taşır.')
    for no,ad,F,L,D in(('605-17','Ön aks mili',5000,(125-46-0),20),('801-17','Arka aks mili',F_ax+0,(102-44),20)):add(no,ad,'Sıçrama: 5 kN',"Kiriş",F/2*L/Zt(D,0),750,1.5)
    Fp_=np.linalg.norm(np.array([0,F_ax])+Fpv);add('701-02','Salıncak pivot mili','Sıçrama: pivot tepkisi','Kiriş',Fp_/2*(106-60)/Zt(22,0),750,1.5)
    add('603-01','Gidon borusu','Uçlarda 1 kN','Kiriş',1000*(400-60)*math.cos(.3)*.62/Zt(22.2,17.2),500,1.5,'Kelepçeye kadar etkin kol 210 mm.')
    add('106-02','Yan ayak','Araç + sürücü dayanması 1,5 kN, 60° ayak','Kiriş',1500*math.cos(math.radians(60))*420/Zt(25,17)/1,355,1.3)
    # krank
    Mk=F_gas/2*(43.5-0)/2;add('201-03','Krank pimi','Yanma basıncı','Kiriş (iki kol arası)',F_gas*(2*18.75)/8/Zt(29,0)*1.0,850,2.0)
    add('201-02','Krank mili, sol muylu','Yanma basıncı, ana yatak kesiti','Kiriş',F_gas/2*(43.5-27)/Zt(25,0),750/1.6,1.5,'Çentik katsayısı 1,6 sınıra uygulandı.')
    add('201-01','Krank mili, sağ muylu','Yanma basıncı + 23 Nm','Kiriş + burulma',math.hypot(F_gas/2*16.5/Zt(25,0),math.sqrt(3)*T_eng*2.5/(math.pi*25**3/16)),750/1.6,1.5,'Tepe tork katsayısı 2,5.')
    ph=17;do,di=17,11;Fw=F_gas;L_=53;l_=18;a_=(26.5-9-0)/2;add('201-10','Piston pimi','Yanma basıncı','Kiriş',Fw*(L_+0-0-l_*.5-(L_-2*(L_-20)/2)*0)/8*0.55/Zt(do,di),850,1.5,'Pim boşlukları 1 mm kabul edildi.')
    m_r=.16+.05+.02+.08;Fi=m_r*om**2*.0268*(1+.268);YUK['F_atalet']=Fi;Aek=14*6*2+16*6*0;add('201-04b','Biyel gövdesi, çekme',f'Atalet {n_max} d/d ({Fi/1000:.1f} kN)','Kesit',Fi/150.,750,2.5,'Kesit alanı 150 mm².')
    add('207-14','Silindir kapak saplaması','Yanma kuvveti / 4 + %100 ön yük','Cıvata',40000/58.0,940,1.2,'M10 10.9, 40 kN ön yük. Ayrılma payı: 4×40/31 = 5,1.')
    # disliler: Lewis + Hertz
    Y=lambda z:.484-2.87/z;BW=[15,11,9,8,7.5,7.5]
    def dis(no,ad,z,m,b,T,z2,no2=None,ad2=None):
        r=z*m/2;Ft=T/r;sb=Ft/(b*m*Y(z)*1.0)*1.3;i=z2/z;sh=189.8*math.sqrt(Ft*1.3/(b*z*m)*(i+1)/i*2.5);add(no,ad,f'Tam tork, {T/1000:.0f} Nm','Lewis eğilme',sb,900,1.3,f'Hertz {sh:.0f} MPa (sınır 1500, SF {1500/sh:.2f}). Diş genişliği {b} mm.')
        R[-1]['hertz']=round(sh);R[-1]['ok']=R[-1]['ok'] and 1500/sh>=1.1
    dis('201-17','Birincil tahrik dişlisi',25,2,9.0,T_eng*1.5,76)
    NO=['202-03','202-08','202-05','202-06','202-04','202-07']
    for k,z in enumerate(gir):
        z2=63-z;zz,tt=(z,T_in) if z<=z2 else (z2,T_in*z2/z);dis(NO[k] ,f'{k+1}. vites çifti',min(z,z2),2,BW[k],tt,max(z,z2))
    add('202-01','Giriş mili','1. vites, burulma+eğilme','Mil',math.sqrt((T_in*1.5/(math.pi*21**3/16))**2*3+(T_in/15/math.cos(.349)*30/Zt(21,0))**2),850,1.5)
    add('202-02','Çıkış mili','1. vites, zincir çekişi','Mil',math.sqrt((T_out1/(math.pi*23**3/16))**2*3+(F_ch*(74-43.5)/Zt(23,0))**2),850,1.5)
    add('802-06','Zincir (520)','1. vites tam tork','Kopma dayanımı',F_ch,35600,4.0,'Birim N.')
    # yaylar
    def yay(no,ad,d,D,F,lim,h=1.2):
        C=D/d;Kw=(4*C-1)/(4*C-4)+.615/C;add(no,ad,f'{F:.0f} N','Yay kayma (Wahl)',8*F*D*Kw/math.pi/d**3,lim,h)
    yay('702-06','Arka ana yay',14,64,160*(66+8),1050,1.1);yay('601-12','Çatal yayı',5,30,4.8*(160+35),1000);yay('209-08','Debriyaj yayı',2.8,16,310,950);yay('207-08','Supap yayı',3.2,20,400,950)
    YUK['k_supap']=80770*3.2**4/(8*20**3*4)
    # rulman omru
    def rul(no,ad,C,P,n,h,p=3):
        L=(C/P)**p*1e6/60/n;R.append(dict(no=no,ad=ad,yuk=f'P = {P/1000:.1f} kN, {n:.0f} d/d',yontem='ISO 281 L10h',sig=round(L),sinir=h,sf=round(L/h,2),hedef=1.0,ok=L>=h,u=None,not_='Değer saat; hedef saat.'))
    rul('201-12','Krank ana rulmanı 6305',22500,F_gas*.18/2+Fi*.2/2,6500,350);rul('605-09','Ön teker rulmanı 6202',7800,W*.45/2,900,1500);rul('801-09','Arka teker rulmanı 6203',9560,W*.55/2+800,950,1500);rul('202-15','Çıkış mili rulmanı 6204',12700,F_ch*.25,1800,500)
    # debriyaj, fren
    N=4*310;mu_c=.12;rm=54;T_c=12*mu_c*N*rm/1000;R.append(dict(no='209-05',ad='Debriyaj paketi',yuk=f'Gerekli {T_in/1000*1.3:.0f} Nm (1,3 pay)',yontem='Sürtünme kapasitesi',sig=round(T_in/1000*1.3,1),sinir=round(T_c,1),sf=round(T_c/(T_in/1000*1.3),2),hedef=1.0,ok=T_c>=T_in/1000*1.3,u=None,not_='4 yay × 310 N, 12 yüzey, µ = 0,12. Birim Nm.'))
    Tb=F_br*.347;p=Tb/(2*.45*2*math.pi/4*.027**2*.108);R.append(dict(no='604-01',ad='Ön fren hidroliği',yuk='1 g yavaşlama',yontem='Hidrolik denge',sig=round(p/1e5,1),sinir=100,sf=round(100/(p/1e5),2),hedef=1.0,ok=p/1e5<=100,u=None,not_=f'Gerekli hat basıncı, bar. Kol kuvveti {p*math.pi/4*.0127**2/6:.0f} N (oran 6).'))
    # disk isinma
    v=100/3.6;Q=.5*(M_wet+M_rid)*v*v*.75;dT=Q/(.67*460);R.append(dict(no='605-13',ad='Ön fren diski',yuk='100→0 km/h tek duruş',yontem='Adyabatik ısınma',sig=round(dT),sinir=400,sf=round(400/dT,2),hedef=1.0,ok=dT<400,u=None,not_='Sıcaklık artışı, °C.'))
# ---------------- sasi kiris modeli ----------------
def sasi():
    PT={p['no']:p for p in json.load(open('work/parts.json'))};N=[];EL=[]
    def node(p):
        p=np.array(p,float)
        for i,q in enumerate(N):
            if np.linalg.norm(q-p)<.5:return i
        N.append(p);return len(N)-1
    def tb(no,D,t,mir=False):
        o=[g for g in PT[no]['g'] if g['op']=='tube'];
        for g_ in o:
            M=np.array(g_['M']).reshape(4,4).T;q=np.array(g_['pts'])*1000;q=q@M[:3,:3].T+M[:3,3]*1000;s=max(1,len(q)//10);q=np.vstack([q[:-1:s],q[-1]])
            for a,b in zip(q,q[1:]):EL.append((node(a),node(b),D,t,no))
    for n,D,t in(('101-02',33,2.5),('101-03',33,2.5),('101-04',27,2),('101-05',27,2),('101-06',25,2.5),('101-07',25,2.5),('101-14',24,2),('102-01',23,1.5),('102-02',23,1.5),('102-03',19,1.5),('102-04',19,1.5)):tb(n,D,t)
    free=len(N);H=[np.array([720-65*cs-690*0,0,0])];ax_=np.array([-sn,cs,0]);pfv=np.array([cs,sn,0]);F0=np.array([720,347,0])-65*pfv;h=[node(F0+ax_*605),node(F0+ax_*660),node(F0+ax_*720)]
    for a,b in zip(h,h[1:]):EL.append((a,b,60,6.5,'101-01'))
    def rig(i,j):EL.append((i,j,40,8,'kaynak'))
    def near(p,sel=None):
        c=[i for i in range(len(N)) if sel is None or any(i in e[:2] and e[4]==sel for e in EL)];return min(c,key=lambda i:np.linalg.norm(N[i]-np.array(p)))
    for s,a,b,c_,d in((1,'101-02','101-04','101-06','x'),(-1,'101-03','101-05','101-07','x')):
        for n in(a,b,c_):
            e0=min((i for e in EL if e[4]==n for i in e[:2]),key=lambda i:np.linalg.norm(N[i]-N[h[1]]));rig(e0,min(h,key=lambda i:np.linalg.norm(N[i]-N[e0])))
        pv=node([-170,400,s*53]);lo=node([-170,300,s*53]);EL.append((pv,lo,30,7,'101-10'));up=min((i for e in EL if e[4]==a for i in e[:2]),key=lambda i:np.linalg.norm(N[i]-N[pv]));EL.append((pv,up,30,7,'101-10'));e1=min((i for e in EL if e[4]==b for i in e[:2]),key=lambda i:np.linalg.norm(N[i]-N[lo]));rig(e1,lo)
        e2=max((i for e in EL if e[4]==c_ for i in e[:2]),key=lambda i:-N[i][0]);rig(e2,near(N[e2],a))
        for n in('102-01','102-03') if s>0 else('102-02','102-04'):
            e=max((i for q in EL if q[4]==n for i in q[:2]),key=lambda i:N[i][0]);rig(e,near(N[e],a));
        n1,n2=('102-03','102-01') if s>0 else('102-04','102-02');e=min((i for q in EL if q[4]==n1 for i in q[:2]),key=lambda i:N[i][0]);rig(e,near(N[e],n2))
        e=[i for q in EL if q[4]=='101-14' for i in q[:2]];k=max(e,key=lambda i:s*N[i][2]);rig(k,near(N[k],a))
    def cross(p,q,D,t,no,sa,sb):
        i,j=near(p,sa),near(q,sb);EL.append((i,j,D,t,no))
    lo=[node([-170,300,s*53]) for s in(1,-1)];EL.append((*lo,24,2,'101-12'))
    cross([210,234,85],[210,234,-85],22,2,'101-13','101-04','101-05');cross([200,827,78],[200,827,-78],20,2,'101-16','101-02','101-03');sh=node([-85,715,0]);
    for s,a in((1,'101-02'),(-1,'101-03')):EL.append((sh,near([-85,715,s*98],a),31,15,'101-15'))
    for x,y,z in((-500,831,68),(-720,854,50)):cross([x,y,z],[x,y,-z],18,1.5,'102-05','102-01','102-02')
    n=len(N);Kg=np.zeros((6*n,6*n));X=np.array(N)
    def ke(e):
        i,j,D,t,_=e;d=D-2*t;L=np.linalg.norm(X[j]-X[i]);Aa=math.pi/4*(D*D-d*d);I=math.pi/64*(D**4-d**4);E,G=205000,79000;k=np.zeros((12,12));a=E*Aa/L;g_=G*2*I/L;c=12*E*I/L**3;b=6*E*I/L**2;e4=4*E*I/L;e2=2*E*I/L
        for p,q,v in((0,0,a),(6,6,a),(0,6,-a),(3,3,g_),(9,9,g_),(3,9,-g_),(1,1,c),(7,7,c),(1,7,-c),(2,2,c),(8,8,c),(2,8,-c),(5,5,e4),(11,11,e4),(5,11,e2),(4,4,e4),(10,10,e4),(4,10,e2),(1,5,b),(1,11,b),(5,7,-b),(7,11,-b),(2,4,-b),(2,10,-b),(4,8,b),(8,10,b)):k[p,q]=k[q,p]=v
        x=(X[j]-X[i])/L;y=np.cross([0,0,1.],x) if abs(x[2])<.95 else np.cross([0,1.,0],x);y/=np.linalg.norm(y);z=np.cross(x,y);r=np.array([x,y,z]);Tt=np.kron(np.eye(4),r);return k,Tt
    KE=[]
    for e in EL:
        k,Tt=ke(e);dof=np.r_[6*e[0]:6*e[0]+6,6*e[1]:6*e[1]+6];Kg[np.ix_(dof,dof)]+=Tt.T@k@Tt;KE.append((k,Tt,dof))
    def solve(fixd,F):
        f=np.zeros(6*n);
        for i,v in F:f[6*i:6*i+len(v)]+=v
        fr=np.setdiff1d(np.arange(6*n),fixd);u=np.zeros(6*n);u[fr]=np.linalg.solve(Kg[np.ix_(fr,fr)],f[fr]);S_={}
        for e,(k,Tt,dof) in zip(EL,KE):
            q=k@Tt@u[dof];D,t=e[2],e[3];A_=math.pi/4*(D*D-(D-2*t)**2);Z=Zt(D,D-2*t)
            for o in(0,6):
                s=math.sqrt((abs(q[o])/A_+math.hypot(q[o+4],q[o+5])/Z)**2+3*(q[o+3]/2/Z)**2)
                if e[4]!='kaynak' and s>S_.get(e[4],(0,))[0]:S_[e[4]]=(s,N[e[0] if o==0 else e[1]].round(0).tolist())
        return u,S_
    pv=[node([-170,400,s*53]) for s in(1,-1)];Mz=lambda i,m:(i,[0,0,0,0,0,m])
    fixp=np.r_[[6*pv[0]+a for a in(0,1,2)],[6*pv[1]+a for a in(0,1,2)],[6*sh+1,6*sh+0]]
    LC={}
    # 1 on fren: baslikta kuvvet cifti
    Fv=pfv*Fp+ax_*Fa;M=float(cat_M(605,-35))
    LC['Tam ön fren']=solve(fixp,[(h[0],Fv.tolist()),Mz(h[0],M*1.0 if True else 0)])
    # 2 sicrama: surucu+motor agirligi 3g
    st=[near([-60,725,s*92],'102-01' if s>0 else '102-02') for s in(1,-1)];fp=[near([-160,313,s*85],'101-04' if s>0 else '101-05') for s in(1,-1)];en=[near([200,262,s*85],'101-04' if s>0 else '101-05') for s in(1,-1)]
    fx2=np.r_[[6*pv[0]+a for a in(0,1,2)],[6*pv[1]+a for a in(0,1,2)],[6*h[0]+1,6*h[0]+2]]
    LC['Sıçrama 3 g']=solve(fx2,[(i,[0,-1.3*g*M_rid*3/2*.9,0]) for i in fp]+[(i,[0,-35*g*3/2,0]) for i in en]+[(sh,[float(-(-us*Fs)[0]),float(us[1]*Fs*1),0])])
    rr=[near([-500,831,s*68],'102-01' if s>0 else '102-02') for s in(1,-1)]
    LC['Yolcu 80 kg, 3 g']=solve(np.r_[fixp,[6*h[0]+1,6*h[0]+2]],[(i,[0,-80*g*3/2,0]) for i in rr])
    # burulma rijitligi
    T=1e6;u,_=solve(np.r_[[6*pv[0]+a for a in range(3)],[6*pv[1]+a for a in range(3)],[6*sh+2]],[(h[1],[0,0,0,T,0,0])]);YUK['burulma_rijitligi']=T/1000/math.degrees(abs(u[6*h[1]+3]));
    AD={'101-01':'Direksiyon boğazı','101-02':'Üst ana boru','101-03':'Üst ana boru','101-04':'Ön alt boru ve beşik','101-05':'Ön alt boru ve beşik','101-06':'Boğaz takviye borusu','101-07':'Boğaz takviye borusu','101-10':'Pivot plakası','101-12':'Alt travers, arka','101-13':'Alt travers, ön','101-14':'Orta travers','101-15':'Amortisör üst travers','101-16':'Üst travers','102-01':'Arka şasi üst borusu','102-02':'Arka şasi üst borusu','102-03':'Arka şasi alt destek','102-04':'Arka şasi alt destek','102-05':'Arka şasi traversi'}
    for no in AD:
        b=max(((LC[l][1].get(no,(0,))[0],l,LC[l][1].get(no,(0,[0]))[1]) for l in LC),key=lambda q:q[0])
        if no in('101-03','101-05','101-07','102-02','102-04'):continue
        if b[0]>0:add(no,AD[no],b[1],'Kiriş FEA',b[0],400,1.3,f'Sınır kaynak yanı 400 MPa. En yüklü nokta {b[2]}.')
    json.dump(dict(N=[q.tolist() for q in N],EL=[(e[0],e[1],e[4]) for e in EL],S={l:{k:v[0] for k,v in LC[l][1].items()} for l in LC}),open('work/sasi.json','w'))
if __name__=='__main__':
    w=sys.argv[1:] or ['fea','an','sasi']
    if 'an' in w:analitik()
    if 'sasi' in w:sasi()
    SEC|={x for x in w if '-' in x}
    if 'fea' in w:fea_all()
    print({k:round(v,1) for k,v in YUK.items()})
    for r in R:print('OK ' if r['ok'] else 'X  ',r['no'],r['ad'],'|',r['yuk'],'|',r['sig'],'/',r['sinir'],'SF',r['sf'],r['not_'][:70])
    json.dump(dict(R=R,FE=FE,YUK=YUK),open('work/analiz.json' if w==['fea','an','sasi'] else 'work/analiz_t.json','w'),ensure_ascii=False,default=float)
