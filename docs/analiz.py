from ortak import *
import sys,math,numpy as np
sys.path.insert(0,H+'/../cad');os.chdir(H+'/../cad')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;plt.rcParams['font.family']='DejaVu Sans'
from figs import ciz
D=json.load(open('work/analiz.json'));R,FE,Y=D['R'],D['FE'],D['YUK'];K=json.load(open('work/kinematik.json'));SA=json.load(open('work/sasi.json'))
tr=lambda x,d=2:f'{x:.{d}f}'.replace('.',',')
os.makedirs('work/fig',exist_ok=True)
G=[h1('1. Özet')]
kot=[r for r in R if not r['ok']]
G+=[P(f"{len(R)} kontrol yapıldı: {len(FE)} parça katı sonlu eleman, şasi ve arka şasi kiriş sonlu eleman, kalanı standart hesap bağıntılarıyla. {len(R)-len(kot)} kontrol hedef emniyet payını sağlıyor"+(f", {len(kot)} kontrol sağlamıyor." if kot else '.'))]
if kot:G+=tab(['Poz','Parça','Yük','Sonuç','Sınır','Pay / hedef'],[[r['no'],r['ad'],r['yuk'],tr(r['sig'],0),r['sinir'],tr(r['sf'])+' / '+tr(r['hedef'],1)] for r in kot],[16,42,50,20,18,24])
G+=[uyari('Hesaplar statiktir ve nominal ölçüler içindir. Yorulma, kaynak kusuru, ısıl gerilme, darbe dinamiği ve üretim sapması ölçülmedi. Sonuçlar hiçbir parça için imalat veya sürüş onayı değildir; bağımsız bir mühendis hesabı ve fiziksel test gerekir.'),
h2('Hesapların tasarımda değiştirdikleri'),P('İlk kontrolde yetersiz çıkan parçalar büyütüldü veya yeniden çizildi:'),*ul(['1. vites dişlisi 7,5 → 15 mm, 2. vites 11, 3. vites 9, 4. vites 8 mm genişlik; vites çatalları yeni konuma alındı.','Salıncak pivot mili Ø17 → Ø22; salıncak profili 3 → 4 mm et.','Debriyaj yayları 160 → 310 N; supap yayı Ø2,8 → Ø3,2; arka yay teli Ø12,5 → Ø14; çatal yayı Ø4,4 → Ø5.','Piston tepesi 5 → 5,8 mm, segman arkası kalınlaştırıldı. Biyel gövdesi küçük göze tam bağlandı.','Ön kaliper bacağın arkasına döndürüldü; braket kesiti büyütüldü, malzeme 42CrMo4 oldu.','Ayaklık, pedal ve kollar daha dayanıklı malzemeye geçti. Üst ana boru 2,5 mm, boğaz takviyesi Ø25 × 2,5 mm.','Rocker’a salıncak mafsalı eklendi; ilk çizimde mekanizma bağlı değildi.','Çatal köprülerinin sıkma cıvataları çatal borusunu kesiyordu; yarıklı kelepçeye çevrildi.']),
h1('2. Yöntem ve doğrulama'),P('Katı modeller STEP geometrisinden ikinci derece dört yüzlü elemanlarla (C3D10) ağlandı ve CalculiX ile doğrusal elastik çözüldü. Yük ve bağlantı yüzeylerine bir eleman boyundan yakın bölgeler gerilme okumasında dışarıda bırakıldı; raporlanan değer kalan düğümlerin %99,95’lik von Mises gerilmesidir.'),
*tab(['Doğrulama: ankastre kiriş 20 × 20 × 200 mm, 1000 N','Teori','Model','Fark'],[['Kök gerilmesi, MPa (x = 6 mm)','145,5','148,9','%2,3'],['Uç çökmesi, mm','0,952','0,950','%0,2']],[90,25,25,30]),
P('Şasi, 6 serbestlik dereceli Euler-Bernoulli kiriş elemanlarıyla modellendi. Motorun şasiye verdiği rijitlik hesaba katılmadı; bu, gerçek burulma rijitliğini düşük gösterir. Kaynaklı bölgelerde 25CrMo4 için 400 MPa sınır kullanıldı.'),
h1('3. Yük durumları'),*tab(['Büyüklük','Değer','Dayanak'],[['Araç + sürücü ağırlığı',f"{Y['W']:.0f} N",'127 kg yaş araç + 100 kg'],['Tam ön fren',f"{Y['F_fren']:.0f} N yatay, {Y['W']:.0f} N dikey",'µ = 1,0, arka teker havada'],['Sıçrama, arka aks','5000 N dikey','Arka statik yükün yaklaşık 4 katı'],['Amortisör kuvveti (sıçrama)',f"{Y['F_amortisor']/1000:.1f} kN".replace('.',','),'Mekanizma dengesi'],['Yanma kuvveti',f"{Y['F_gas']/1000:.1f} kN".replace('.',','),'70 bar, Ø77 mm'],['Piston atalet kuvveti',f"{Y['F_atalet']/1000:.1f} kN".replace('.',','),'10 500 d/d'],['Giriş mili / çıkış mili momenti',f"{Y['T_in']:.0f} / {Y['T_out1']:.0f} Nm",'23 Nm, 1. vites'],['Zincir çekişi',f"{Y['F_zincir']:.0f} N",'1. vites'],['Ayaklık / fren pedalı / kollar','2000 / 600 / 300 N','Sürücü yükü kabulü']],[55,55,60]),
h1('4. Arka süspansiyon kinematiği'),P('Amortisör 66 mm çalışırken arka teker 250 mm hareket eder. Kaldıraç oranı sona doğru düşer; böylece yay teker tarafında gittikçe sertleşir.')]
t=np.array(K['tablo'],float);fig,ax=plt.subplots(1,2,figsize=(9,3.2),dpi=140)
ax[0].plot(t[:,0],t[:,2],color='#0d5c63',lw=2);ax[0].set_ylabel('Kaldıraç oranı (teker / amortisör)');ax[1].plot(t[:,0],t[:,3],color='#c97a10',lw=2);ax[1].set_ylabel('Yay kuvveti, tekerde (N)')
for a in ax:a.set_xlabel('Teker hareketi (mm)');a.spines[['top','right']].set_visible(0);a.grid(alpha=.25)
fig.tight_layout();fig.savefig('work/fig/kin.png');plt.close(fig);G+=img('work/fig/kin.png',165)
G+=[h2('Hareket boşluğu taraması'),P('Direksiyon ±36°, ön strok 0–160 mm ve arka teker −90/+160 mm konumlarında hareketli gruplar sabit parçalara karşı kesiştirildi. İstenmeyen temas bulunmadı. Kablo ve hortumlar, zincir, motorun iç parçaları ve ağı kurulamayan sol karter bu taramanın dışındadır; bunların boşluğu ilk montajda ölçülmelidir. Dayama yaklaşık 36°’de devreye girer.'),h1('5. Şasi ve arka şasi')]
Nn=np.array(SA['N']);cm=plt.cm.turbo;fig,axs=plt.subplots(1,len(SA['S']),figsize=(11,3.4),dpi=140)
for a,(l,s) in zip(axs,SA['S'].items()):
    for i,j,n in SA['EL']:
        if n=='kaynak':continue
        a.plot(Nn[[i,j],0],Nn[[i,j],1],color=cm(min(1,s.get(n,0)/400)),lw=3)
    a.set_title(l,fontsize=9);a.set_aspect('equal');a.axis('off')
cb=fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(0,400),'turbo'),ax=axs,shrink=.8,pad=.01);cb.set_label('En büyük gerilme, MPa');fig.savefig('work/fig/sasi.png',bbox_inches='tight');plt.close(fig)
G+=img('work/fig/sasi.png',170,'Renk her borunun en yüksek gerilmesidir.')
G+=[P(f"Direksiyon boğazı ile salıncak pivotu arasında burulma rijitliği {Y['burulma_rijitligi']:.0f} Nm/° (motorsuz).")]
G+=tab(['Poz','Parça','Belirleyici yük','Gerilme, MPa','Sınır','Pay','Hedef'],[[r['no'],r['ad'],r['yuk'],tr(r['sig'],0),r['sinir'],tr(r['sf']),tr(r['hedef'],1)] for r in R if r['yontem']=='Kiriş FEA'],[17,48,42,22,15,13,13])
G+=[h1('6. Katı parça sonlu eleman sonuçları')]+tab(['Poz','Parça','Yük','Gerilme, MPa','Sınır','Pay','Hedef','Yer değiştirme, mm'],[[r['no'],r['ad'],r['yuk'],tr(r['sig'],0),r['sinir'],tr(r['sf']),tr(r['hedef'],1),tr(r['u'])] for r in R if r['yontem']=='FEA'],[16,38,42,18,14,12,13,17])
V={'201-06':(35,-30),'602-01':(20,-35),'602-07':(20,-35),'701-01':(200,30),'104-01':(120,-20),'604-07':(0,0),'704-07':(0,0),'802-04':(0,0),'201-04':(0,0)}
row=[]
for f in FE:
    o=f'work/fig/{f["name"]}.png';r=next(q for q in R if q['no']==f['name'] and q['yontem']=='FEA');ciz(f['name'],o,view=V.get(f['name']),lim=max(1,r['sig']*1.0))
    row.append([Image(o,82*mm,82*mm*.72),P(f"{r['no']} {r['ad']}. {r['yuk']}. {f['eleman']} eleman, pay {tr(r['sf'])}.",CAP)])
G+=[Table([row[i:i+2] if len(row[i:i+2])==2 else row[i:i+2]+[''] for i in range(0,len(row),2)],colWidths=[85*mm]*2,style=[('VALIGN',(0,0),(-1,-1),'TOP')])]
G+=[h1('7. Motor ve aktarma hesapları')]+tab(['Poz','Parça','Yük','Yöntem','Sonuç','Sınır','Pay / hedef','Not'],[[r['no'],r['ad'],r['yuk'],r['yontem'],tr(r['sig'],0),r['sinir'],tr(r['sf'])+' / '+tr(r['hedef'],1),r['not_']] for r in R if r['yontem'] not in('FEA','Kiriş FEA')],[15,30,30,22,14,13,17,29],6.6)
G+=[h1('8. Analiz edilmeyen parçalar'),P('Aşağıdaki imalat parçaları için ayrı dayanım hesabı yapılmadı. Karter, kapak ve silindir dökümleri önemli bir boşluktur: ağ kurulamadığı için sonuç verilmedi. Üretimden önce ayrı bir modelle çözülmeleri gerekir.')]
an={r['no'][:6] for r in R};im=[p for p in PT if p['t']=='İmalat' and p['no'] not in an]
B1=set('204-01 205-02 206-02 206-03 207-02 208-06 208-01 208-02 209-02 209-04 209-07 203-01 203-02 203-03 203-04 201-13 601-03 601-04 601-11 605-01 801-01 605-14 801-14 702-01 702-02 702-09 101-22 302-10 103-01 103-02 103-03 103-04 401-01 603-02 603-03 702-07 702-08 106-01'.split())
sim={'101-03','101-05','101-07','101-11','102-02','102-04','105-02','105-04','604-18','209-03',*[f'202-{i:02d}' for i in range(9,15)]}
for bas,S in(('Yük taşır, hesaplanmalı',[p for p in im if p['no'] in B1]),('Simetriği veya eş dişlisi hesaplandı',[p for p in im if p['no'] in sim]),('Düşük yüklü, burç, kapak, kaporta ve bağlantı parçası',[p for p in im if p['no'] not in B1|sim])):
    G+=[h2(f'{bas} ({len(S)})'),P('; '.join(p['no']+' '+p['n'] for p in S)+'.',PS('s',parent=B,fontSize=8,leading=11.5))]
yap(H+'/04_Dayanim_Analizi.pdf','Dayanım Analizi Raporu','BZK-DA-01','',G,['Yük durumları, sonlu eleman sonuçları, motor ve aktarma hesapları, kinematik ve hesaplanmayan parçaların listesi.'])
