from ortak import *
import collections
im=[p for p in PT if p['t']=='İmalat'];q=lambda p:len(p['at'])
KR={'A':set('101-01 101-02 101-03 101-04 101-05 101-06 101-07 101-10 101-11 101-15 101-25 101-26 201-01 201-02 201-03 201-04 201-06 201-10 601-01 601-02 601-03 601-04 602-01 602-02 602-07 603-01 604-07 604-18 605-01 605-13 605-17 701-01 701-02 702-02 702-09 703-01 703-02 704-07 704-17 801-01 801-13 801-17 802-04 401-01'.split())}
def rota(p):
    n,m,s,no=p['n'],p['m'],p['s'],p['no']
    if 'dişli' in n.lower() and m=='C16' or no in('207-12',):return 'Tornalama, azdırma, çapak alma, sementasyon 0,6–0,8 mm (58–62 HRC), taşlama, faz ve salgı ölçümü'
    if no=='201-06':return 'Dövme ham parça, tornalama (oval ve konik etek), segman kanalı, pim deliği honlama, etek grafit kaplama'
    if no=='201-04':return 'Dövme veya kütükten CNC, normalize + QT, bilyalı dövme, göz honlama, ağırlık eşleştirme'
    if no in('201-01','201-02'):return 'Kütükten tornalama ve freze, QT, muylu taşlama, pim deliği honlama (sıkı geçme), manyetik kontrol'
    if no.startswith('208-0') and m=='GG':return 'Döküm (çil kam), ön tornalama, muylu taşlama, CNC kam taşlama, fosfat'
    if m=='X45':return 'Dövme ham, sap taşlama, sap ucu sertleştirme, 45° yüzey taşlama, sap nitrasyonu'
    if m=='GG':return 'Savurma döküm veya çubuktan tornalama, taşlama, montaj sonrası işleme/honlama'
    if m=='ALD':return 'Kum döküm (prototip: basılı kum kalıp), T6, X-ışını veya BT, CNC 2 bağlama, sızdırmazlık testi, yıkama'
    if m=='CRM' and no[:3] in('101','102'):return 'Boru kesme, bükme (R ≥ 3D), uç ağızlama, fikstürde puntalama, TIG kaynak, NDT'
    if m=='CRM':return 'Tornalama/taşlama, QT, yüzey sertleştirme veya sert krom 20–30 µm, hidrojen giderme 200 °C 4 saat, süper finiş'
    if m=='C42':return 'CNC tornalama/freze, QT 30–34 HRC, taşlama, fosfat veya sert krom'
    if m=='C16':return 'Tornalama, sementasyon 58–62 HRC, taşlama'
    if m=='C100':return 'Tornalama, sertleştirme 60 HRC, taşlama'
    if m=='S355':return 'Lazer veya CNC kesim, büküm, delik ve diş, kaynaklıysa ilgili grupta kaynak, çinko-nikel veya toz boya'
    if m=='A75':return 'Kütükten CNC (2 bağlama), kenar kırma, sert eloksal 25 µm; kaynak yapılmaz'
    if m=='A60':
        if 'kaynak' in s.lower():return 'Kesim, CNC uç parçalar, fikstürde TIG/MIG kaynak (4043/5356), T6 yeniden ısıl işlem, bitirme işleme'
        return 'Kütükten veya saçtan CNC/lazer, çapak alma, eloksal 10–15 µm'
    if m=='X5':return 'Sac kesim, büküm/yuvarlama, TIG kaynak (arka gaz Ar), pasivasyon'
    if m=='X30':return 'Lazer kesim, sertleştirme 32–38 HRC, çift yüzey taşlama, yassılık kontrolü'
    if m in('PP','ABS','PA','PC'):return 'Prototip: SLS/MJF baskı veya vakum döküm. Seri: enjeksiyon'
    if m=='PE':return 'Rotasyonel kalıplama, delik işleme, sızdırmazlık testi 0,3 bar' if no=='401-01' else 'Prototip: CNC/baskı. Seri: şişirme veya enjeksiyon'
    if m=='EPDM':return 'Kalıpta vulkanizasyon, 60 Shore A'
    return 'CNC talaşlı imalat' if m!='ELK' else 'PCB üretimi ve dizgi (electronics/dashboard/pcb)'
G=[h1('1. Kapsam ve tasarımın durumu'),P('Bu plan, parça listesindeki imalat kalemlerinin üretimini, satın alınacak kalemleri, kalite kontrollerini ve prototip akışını tanımlar. Her imalat parçasının ölçüleri kendi teknik resminde, katı modeli STEP dosyasındadır. Çelişki olursa teknik resim geçerlidir.'),
uyari('Tasarım bilgisayar ortamında çakışma, hareket ve dayanım kontrolünden geçti. Hiçbir parça üretilmedi, ölçülmedi, yorulma testine girmedi. İlk talaş kaldırılmadan önce resimlerin bir makine mühendisi tarafından onaylanması, A sınıfı parçaların (bölüm 5) bağımsız hesapla doğrulanması gerekir.'),
h2('Araç özeti'),*tab(['Özellik','Değer'],[['Motor','Tek silindir, su soğutmalı, DOHC 4 supap, 77 × 53,6 mm, 249,6 cm³, 11:1'],['Aktarma','6 vites; 3,20 / 2,32 / 1,63 / 1,25 / 1,03 / 0,85; birincil 3,04; zincir 520, 14/40'],['Hesap momenti','Krankta 23 Nm (tasarım kabulü, dinamometre ölçümü değil)'],['Şasi','25CrMo4 boru, 6061 salıncak, ön strok 160 mm, arka teker hareketi 250 mm'],['Fren','Ön Ø256, arka Ø220 mm disk'],['Kütle',f"Modelden kuru ≈ {sum(p['kg']*q(p) for p in PT):.0f} kg"],['Parça listesi',f"{len(PT)} kalem: {len(im)} imalat, {sum(p['t']=='Standart' for p in PT)} standart, {sum(p['t']=='Satın alma' for p in PT)} satın alma"]],[40,130]),
h1('2. Üretim akışı ve onay kapıları'),P('Sıra, uzun süren ve birbirini bekleyen işlere göre kuruldu. Kapı koşulu sağlanmadan sonraki aşamaya geçilmez.'),
*tab(['Aşama','İş','Çıkış koşulu (kapı)'],[
['0. Tasarım onayı','Resim gözden geçirme, tolerans zinciri, bağımsız dayanım hesabı, tedarikçi üretilebilirlik görüşü','İmzalı resim seti, açık konu listesi (bölüm 9) kapatılmış'],
['1. Uzun tedarik','Karter, silindir, kapak döküm kalıpları; dövme piston; lastik, jant, amortisör keçeleri; ECU','Sipariş ve sertifika (EN 10204 3.1) listesi'],
['2. Fikstürler','Şasi ve salıncak kaynak fikstürü, krank presleme fikstürü, karter hat delme aparatı','Fikstür ölçüm raporu; pim konumu ±0,1 mm'],
['3. İlk parça','Her kalemden 1 adet, tam ölçüm','İlk parça raporu: resimdeki tüm ölçüler'],
['4. Alt gruplar','Şasi kaynağı, tekerlek örme, krank montajı, süspansiyon','Grup kontrol kartları'],
['5. Motor montajı','Montaj talimatı bölüm 3','Motor son kalite kontrolü (ayrı belge)'],
['6. Motor test standı','İlk çalıştırma, rodaj, güç ölçümü, ECU haritası','Sızıntı yok, yağ basıncı ve sıcaklık sınırda, söküm muayenesi temiz'],
['7. Araç montajı','Montaj talimatı bölüm 4–8','Araç son kontrol listesi'],
['8. Kapalı saha','Yalnız kapalı alanda, düşük hızda, veri kayıtlı deneme','Çatlak, gevşeme ve ölçü değişimi yok'],
['9. Onay','Fren, elektromanyetik uyumluluk, gürültü, emisyon ve aydınlatma testleri','Tip onayı veya münferit onay. Bu olmadan trafiğe çıkılmaz']],[30,82,58]),
h1('3. Üretim yöntemleri'),P('İlk 1–3 araç için kalıp yatırımı yapılmaz. Döküm parçalar basılı kum kalıpla, plastikler SLS/MJF baskı veya vakum dökümle üretilir. Aynı katı modeller seri kalıba da uygundur; döküm eğimi 1,5° ve et kalınlığı 3,5–5 mm olarak alınmıştır.')]
c=collections.defaultdict(lambda:[0,0,0.]);
for p in im:c[p['m']][0]+=1;c[p['m']][1]+=q(p);c[p['m']][2]+=p['kg']*q(p)
G+=[h2('İmalat parçalarının malzeme dağılımı')]+tab(['Malzeme','Kalem','Adet','Net kütle, kg'],[[MAT.get(m,'Karma (devre kartı)'),a,b,f'{k:.2f}'.replace('.',',')] for m,(a,b,k) in sorted(c.items(),key=lambda t:-t[1][2])],[80,25,25,40])
G+=[h1('4. Kritik parçaların operasyon planı')]
OP={'Sağ ve sol karter (204-01, 205-02)':['Kum döküm AlSi9Cu3; besleyici yatak gövdelerinin üstünde. Isıl işlem T6.','X-ışını: yatak gövdelerinde ve M10 saplama köklerinde Ø1 mm üzeri gözenek kabul edilmez.','1. bağlama: birleşme yüzeyi freze, yassılık 0,05 mm, 2 merkezleme pimi deliği Ø10 H7.','İki karter pimlenir ve cıvatalanır. Krank, balans, giriş ve çıkış mili yatakları tek bağlamada işlenir. Eksenler arası ±0,02 mm, eş eksenlilik 0,02 mm, paralellik 0,02/100.','Silindir oturma yüzeyi krank eksenine 0,05 mm dik.','Yağ kanalları delinir, tapalanır, 6 bar yağ ile test edilir. Gövde 0,5 bar hava ile sızdırmazlık testi.','Ultrasonik yıkama, yağ kanallarında endoskop kontrolü.'],
'Silindir bloğu ve gömlek (206-02, 206-03)':['Gömlek 0,04–0,06 mm sıkılıkla, blok 180 °C ısıtılarak çakılır.','Kapak tarafı yüzeyi işlenir; gömlek çıkıntısı 0,03–0,06 mm.','Tork plakası bağlıyken honlama: Ø77,000–77,015, silindiriklik 0,008 mm, çapraz açı 45°, Rk 0,6–1,0 µm.','Su ceketi 2 bar hava testi, 5 dakika, kabarcık yok.'],
'Silindir kapağı (207-02)':['Döküm, T6, alt yüzey işleme (yassılık 0,04 mm).','Supap kılavuzları ve bagalar 160 °C ısıtılmış kapağa azotla soğutularak çakılır.','Kılavuz raybalama Ø5 H7, aynı bağlamada 45° baga kesimi; genişlik 1,0–1,2 mm; kılavuza göre salgı 0,03 mm.','Eksantrik yatakları kepler bağlıyken hat işlenir.','Vakum testi: her supap çifti 0,8 bar vakumda 30 s.'],
'Krank mili grubu (201-01…05)':['Kollar 42CrMo4 QT; muylular 0,3 mm paylı tornalanır, taşlanır, R1,5 köşe haddelenir.','Pim deliği Ø29’a göre 0,07–0,09 mm sıkılıkla honlanır.','Pim, rulman ve biyel hidrolik preste kare fikstürde birleştirilir. Presleme kuvveti kaydedilir (beklenen 80–140 kN; altı reddedilir).','İki uçtan V blokta muylu salgısı en çok 0,03 mm; bakır çekiçle ayar.','Biyel yan boşluğu 0,25–0,55 mm. Statik balans: döner kütlenin %100’ü + öteleme kütlesinin %50’si; kalan 1. derece kuvvet balans miliyle alınır.','Bitmiş grupta manyetik parçacık kontrolü.'],
'Biyel ve piston (201-04, 201-06)':['Biyel gözleri 100,00 ±0,02 mm, paralellik 0,02/100, burulma 0,04/100.','Gövdeye Almen 0,20–0,30 A bilyalı dövme.','Piston etek çapı 76,955–76,965 (etek alt ucundan 10 mm yukarıda, pime dik).','Piston, pim, segman takımı kütlesi kayıt altına alınır; tasarım kabulü 230 g.'],
'Dişli kutusu (202-xx)':['Dişler modül 2, 20°, kalite sınıfı ISO 6. Genişlikler yük hesabına göre 7,5–15 mm: 1. vites 15, 2. vites 11 mm.','Sementasyon 0,6–0,8 mm; diş dibi bilyalı dövme.','Mil frezeleri ve kavrama dişleri sertleştirme sonrası kontrol edilir; kavrama açısı 5° ters.','Eksen aralığı 63,00 ±0,02 mm; diş boşluğu 0,06–0,12 mm.'],
'Ana şasi (101-xx)':['Borular bükülür, uçlar ağızlanır; ağız boşluğu en çok 0,5 mm.','Fikstür referansı: salıncak pivotu (A), direksiyon boğazı ekseni (B), orta düzlem (C).','Punta sırası: pivot plakaları, üst borular, boğaz, alt borular, takviyeler, traversler, kulaklar.','TIG, dolgu ER80S-D2 (Ø1,6), 70–110 A, argon 10 L/dk, boru içi argon. Kaynaklar çapraz ve simetrik sırayla; paso arası en çok 150 °C.','Boğaz ve pivot yuvaları kaynaktan sonra işlenir. Boğaz ekseni ile pivot ekseni diklik 0,2°, orta düzlem kaçıklığı 1,0 mm içinde.','%100 gözle, boğaz ve pivot bölgesinde manyetik parçacık. Fosfat + toz boya 60–80 µm; şasi numarası boğazın sağına.'],
'Salıncak (701-01)':['6061 kutu profil ve CNC mafsal; TIG 4043 değil 5356 dolgu kullanılmaz ısıl işlemden önce; 4643 dolgu ile kaynak, sonra çözme + yaşlandırma T6.','Kaynak sonrası pivot ve aks yuvaları birlikte işlenir, paralellik 0,1/200.','Sıvı penetrant kontrolü. Isıl işlemsiz bırakılırsa kaynak yanı sınırı 115 MPa’ya düşer ve parça kabul edilmez.'],
'Çatal ve köprüler (601, 602)':['İç boru Ø41 f7, sert krom, Ra 0,1, doğrusallık 0,05/500.','Dış kovan 7075, iç burç yuvaları H8, eloksal sonrası honlama.','Köprüler tek bağlamada: iki çatal yuvası ve mil yuvası paralellik 0,03/100; yarık 2 mm en son açılır.','Direksiyon mili alt köprüye 0,03–0,05 mm sıkı geçme.'],
'Yakıt deposu (401-01)':['Rotasyonel HDPE, en ince et 3,5 mm.','0,3 bar hava, su altında 5 dakika, kabarcık yok.','Pompa halkası gömme parçaları 12 Nm çekme torkuna dayanmalı.']}
OP['Salıncak (701-01)'][0]='6061 kutu profil ve CNC mafsallar fikstürde TIG ile, 4643 dolguyla kaynatılır. Ardından çözündürme ve yaşlandırma ile T6 geri kazandırılır.'
for k,v in OP.items():G+=[KeepTogether([h2(k)]+ol(v)[:3])]+[Paragraph(t,LI,bulletText=f'{i+4}.') for i,t in enumerate(v[3:])]
G+=[h1('5. Parça sınıfları ve kalite planı'),*tab(['Sınıf','Tanım','Kontrol'],[['A','Kırılması can güvenliğini etkiler: şasi, salıncak, çatal, aks, fren, krank, biyel','%100 ölçü, malzeme sertifikası 3.1, sertlik, NDT (MT/PT/RT), seri numarası, kayıt saklama'],['B','Kırılması aracı durdurur: dişliler, miller, gövde dökümleri, soğutma, yakıt','İlk parça tam ölçüm, sonra kritik ölçüler %100, sertlik %10'],['C','Görünüm ve koruma parçaları','İlk parça tam, sonra görsel ve takma denemesi']],[14,76,80]),
h2('Ölçme donanımı'),*ul(['Koordinat ölçüm cihazı (belirsizlik ≤ 5 µm): karter, kapak, köprü, şasi referansları.','Delik komparatörü 1 µm, mikrometre 1 µm, yüzey pürüzlülük cihazı.','Rockwell ve Vickers sertlik; sementasyon derinliği için kesit numunesi.','Dişli ölçümü: profil, helis, adım; yoksa bilya üstü ölçü.']),
h1('6. Geçme ve boşluk tablosu'),P('Değerler montajdan önce ölçülür. Ölçülen değer motor kalite kontrol kartına yazılır.')]
G+=tab(['Yer','Geçme veya boşluk','Kontrol sınırı'],[['Piston, silindir','Boşluk','0,035–0,060 mm'],['Piston pimi, piston','Boşluk','0,004–0,014 mm'],['Piston pimi, biyel küçük göz','Boşluk','0,012–0,025 mm'],['Krank rulmanı 6305, karter','Ø62 K7, sıcak geçme (karter 100 °C)','–0,021…+0,009 mm'],['Krank rulmanı, muylu','Ø25 k5','0,002–0,011 mm sıkı'],['Mil rulmanı 6204, karter / mil','Ø47 K7 / Ø20 k5','Elle dönmez, 80 °C ile girer'],['Eksantrik mili, yatak','Yağ boşluğu','0,025–0,060 mm'],['Supap sapı, kılavuz','Emme / egzoz','0,010–0,035 / 0,025–0,050 mm'],['Supap kılavuzu, kapak','Sıkı','0,030–0,050 mm'],['Tekerlek rulmanı, göbek','Ø N7','Sıkı, göbek 80 °C'],['Aks, burç','Ø20 f7/H8','0,020–0,074 mm'],['Salıncak burcu, iğneli rulman','Ø28 h6','0,015–0,040 mm'],['Yağ pompası rotorları','Uç boşluğu / yan boşluk','0,05–0,15 / 0,03–0,08 mm'],['Fren diski','Kalınlık farkı / salgı','0,015 / 0,15 mm']],[55,65,50])
G+=[P('Resimde tolerans yazılmayan ölçüler ISO 2768-mK, dökümler ISO 8062 CT8, kaynaklı gruplar ISO 13920-BF.')]
G+=[h1('7. Parça bazında üretim listesi'),P('Sınıf A parçalar koyu yazıldı. Resim ve STEP dosyası poz numarasıyla adlandırılmıştır.')]
L=None;R=[]
for p in im:
    if p['sys']!=L:
        if R:G+=tab(['Poz','Parça','Adet','Malzeme ve ölçü','Operasyon sırası'],R,[15,37,10,44,64],6.8)
        R=[];L=p['sys'];G+=[h2(L)]
    a=p['no'] in KR['A'];b=lambda t:f'<b>{t}</b>' if a else t
    R.append([b(p['no']),b(p['n']),q(p),MAT.get(p['m'],'FR-4')+'<br/>'+p['s'],rota(p)])
G+=tab(['Poz','Parça','Adet','Malzeme ve ölçü','Operasyon sırası'],R,[15,37,10,44,64],6.8)
G+=[h1('8. Satın alma ve standart parça listesi'),P('Marka belirtilmedi; ölçü ve sınıf sağlandığında eşdeğer kullanılabilir. Fren hortumu, balata, lastik, ayna, lamba ve reflektörlerde E işareti aranır.')]
for t in('Satın alma','Standart'):
    G+=[h2(t)]+tab(['Poz','Kalem','Adet','Ölçü','Sistem'],[[p['no'],p['n'],q(p),p['s'],p['sys']] for p in PT if p['t']==t],[16,55,12,55,32],6.8)
G+=[h1('9. Üretimden önce kapatılacak açık konular'),P('Modelde bilinen eksikler ve kabuller şunlardır. Üretim onayından önce çözülmelidir.')]+ol(['<b>Aks sıkma cıvataları:</b> aks pabuçlarında M8 sıkma cıvatası ve yarık modellenmedi; resme eklenmeli.','<b>Vites kavrama dişleri:</b> dişlilerin yan kavrama (dog) geometrisi sadeleştirildi; kavrama profili ve tambur kanal eğrisi kinematik olarak doğrulanmalı.','<b>Eksantrik profili:</b> kalkma değerleri verildi, ivme ve yay ayrılması hesabı ölçülmüş profil üzerinden yapılmalı.','<b>Soğutma ve yağlama debisi:</b> akış hesabı yapılmadı; test standında ölçülecek.','<b>Ateşleme ve yakıt haritası:</b> ECU satın alınır, harita dinamometrede çıkarılır.','<b>Yorulma:</b> hesaplar statiktir. Şasi, salıncak ve köprüler için ölçülmüş yol yüküyle yorulma testi gerekir.','<b>Kablo ve hortum boyu:</b> direksiyon ±36° ve süspansiyon stroku boyunca gaz, debriyaj, fren hatlarının serbest hareketi ilk şaside denenip boylar kesinleşecek.','<b>Gösterge kartı:</b> çizim ve yazılım hazır, donanım üzerinde denenmedi; ISO 16750 ve EMC testleri açık.','<b>Yasal onay:</b> tip onayı veya münferit onay alınmadan trafikte kullanılamaz.'])
yap(H+'/01_Uretim_Plani.pdf','Üretim Planı','BZK-UP-01','',G,['Konsept tasarımın prototip üretimi için operasyon sıraları, geçmeler, kalite planı ve tedarik listesi.'])
