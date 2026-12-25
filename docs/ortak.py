import json,os,re
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors as C
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.tableofcontents import TableOfContents
FD='/usr/share/fonts/truetype/dejavu/';pdfmetrics.registerFont(TTFont('D',FD+'DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DB',FD+'DejaVuSans-Bold.ttf'));pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='D',boldItalic='DB')
H=os.path.dirname(os.path.abspath(__file__));PT=json.load(open(H+'/../cad/work/parts.json'));N={p['no']:p for p in PT};LIS=json.load(open(H+'/img/liste.json'))
B=PS('b',fontName='D',fontSize=9.6,leading=14,spaceAfter=5);LI=PS('li',parent=B,leftIndent=14,bulletIndent=2,spaceAfter=3);H1=PS('h1',keepWithNext=1,fontName='DB',fontSize=16,leading=21,spaceBefore=4,spaceAfter=8,textColor=C.HexColor('#0d5c63'));H2=PS('h2',keepWithNext=1,fontName='DB',fontSize=11.5,leading=16,spaceBefore=9,spaceAfter=4);T_=PS('t',fontName='D',fontSize=7.6,leading=10);TH=PS('th',parent=T_,fontName='DB',textColor=C.white);CAP=PS('c',parent=B,fontSize=8,leading=11,textColor=C.HexColor('#555555'));W_=PS('w',parent=B,backColor=C.HexColor('#fff1dc'),borderColor=C.HexColor('#c97a10'),borderWidth=.8,borderPadding=6,spaceBefore=10,spaceAfter=11)
P=lambda t,s=B:Paragraph(t,s)
def h1(t):return P(t,H1)
def h2(t):return P(t,H2)
def ul(L):return [Paragraph(t,LI,bulletText='•') for t in L]
def ol(L):return [Paragraph(t,LI,bulletText=f'{i+1}.') for i,t in enumerate(L)]
def uyari(t):return P('<b>Uyarı.</b> '+t,W_)
def tab(head,rows,w,sz=None):
    f=PS('x',parent=T_,fontSize=sz or 7.6,leading=(sz or 7.6)*1.3);t=Table([[P(x,TH) for x in head]]+[[P(str(x),f) for x in r] for r in rows],colWidths=[x*mm for x in w],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),C.HexColor('#0d5c63')),('GRID',(0,0),(-1,-1),.35,C.HexColor('#b8c2c4')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[C.white,C.HexColor('#f4f7f7')]),('TOPPADDING',(0,0),(-1,-1),2.5),('BOTTOMPADDING',(0,0),(-1,-1),2.5),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]));return [t,Spacer(1,8)]
def img(f,w=170,cap=None):
    from PIL import Image as I
    a,b=I.open(f).size;o=[Image(f,w*mm,w*mm*b/a)]
    return [KeepTogether(o+([P(cap,CAP)] if cap else []))]
def subimg(ad,w=165):
    for i,(s,bs) in enumerate(LIS):
        for j,b in enumerate(bs):
            if b==ad:return img(f'{H}/img/s_{i}_{j}.jpg',w,'Kırmızı nokta parçanın merkezidir; numara parça listesindeki poz numarasıdır.')
    raise KeyError(ad)
class Doc(BaseDocTemplate):
    def __init__(s,f,bas,no):
        super().__init__(f,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=22*mm,bottomMargin=20*mm,title='Bozkır 250 '+bas,author='Bozkır 250 projesi');s.bas=bas;s.no=no
        s.addPageTemplates([PageTemplate('k',[Frame(20*mm,20*mm,170*mm,255*mm,id='f')],onPage=s.kapak),PageTemplate('n',[Frame(20*mm,18*mm,170*mm,256*mm,id='f',leftPadding=0,rightPadding=0)],onPage=s.sayfa)])
    def kapak(s,c,d):pass
    def sayfa(s,c,d):
        c.setFont('D',7.5);c.setFillColor(C.HexColor('#555555'));c.drawString(20*mm,284*mm,f'Bozkır 250 | {s.bas}');c.drawRightString(190*mm,284*mm,s.no+' Rev. A | 25.12.2026');c.setStrokeColor(C.HexColor('#b8c2c4'));c.line(20*mm,282*mm,190*mm,282*mm);c.drawString(20*mm,10*mm,'KONSEPT TASARIM. İmalat ve yol kullanımı için bağımsız mühendis onayı yoktur.');c.drawRightString(190*mm,10*mm,str(d.page))
    def afterFlowable(s,f):
        if isinstance(f,Paragraph) and f.style.name in('h1','h2'):
            l=0 if f.style.name=='h1' else 1;k=f'k{id(f)}';s.canv.bookmarkPage(k);s.canv.addOutlineEntry(f.getPlainText(),k,l,l==0);s.notify('TOCEntry',(l,f.getPlainText(),s.page,k)) if l==0 else None
def yap(f,bas,no,alt,govde,ozet):
    d=Doc(f,bas,no);toc=TableOfContents();toc.levelStyles=[PS('t1',fontName='D',fontSize=10,leading=17)]
    S=[Spacer(1,20*mm),P('BOZKIR 250',PS('k1',fontName='DB',fontSize=30,leading=38,textColor=C.HexColor('#0d5c63'))),P(bas,PS('k2',fontName='DB',fontSize=19,leading=26,spaceAfter=8)),P(alt,PS('k3',parent=B,fontSize=11,leading=16,spaceAfter=10)),Image(H+'/img/genel.jpg',170*mm,113.3*mm),Spacer(1,6*mm)]+[P(x) for x in ozet]+[P(f'Belge {no}, revizyon A, 25.12.2026',CAP),NextPageTemplate('n'),PageBreak(),P('İçindekiler',PS('i',parent=H1)),toc,PageBreak()]
    d.multiBuild(S+govde);print(f,d.page)
MAT={'CRM':'25CrMo4 çelik','S355':'S355 çelik','A60':'6061-T6 alüminyum','A75':'7075-T6 alüminyum','ALD':'AlSi9Cu3 döküm','C42':'42CrMo4 +QT','C16':'16MnCr5 sementasyon','X5':'X5CrNi18-10','X30':'X30Cr13','X45':'X45CrSi9-3','TI':'Dövme Al-Si piston alaşımı','GG':'Dökme demir','CUZ':'Pirinç/bronz','C100':'100Cr6','PA':'PA66-GF30','PP':'PP kopolimer','PE':'HDPE','EPDM':'EPDM','PC':'Polikarbonat','ABS':'ABS','S235':'S235'}
