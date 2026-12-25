"""Imalat parcalari icin A3 teknik resim (PDF + DXF). ISO 1. aci izdusum."""
import json,os,sys,math,re,signal,time
import numpy as np
from solid import *
import importlib
fin=importlib.import_module('02_finish')
from clash import tess
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape,HLRBRep_PolyAlgo,HLRBRep_PolyHLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.BRepAdaptor import BRepAdaptor_Curve,BRepAdaptor_Surface
from OCP.GCPnts import GCPnts_QuasiUniformDeflection,GCPnts_AbscissaPoint
from OCP.GeomAbs import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from shapely.geometry import Polygon,LineString,MultiLineString
from shapely.ops import unary_union
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import ezdxf
from multiprocessing import Pool
FD='/usr/share/fonts/truetype/dejavu/';pdfmetrics.registerFont(TTFont('D',FD+'DejaVuSansCondensed.ttf'));pdfmetrics.registerFont(TTFont('DB',FD+'DejaVuSansCondensed-Bold.ttf'))
W='work/';PT=fin.PT;DATE='25.12.2026'
tr=lambda x,d=1:(f'{x:.{d}f}'.rstrip('0').rstrip('.') if d else f'{x:.0f}').replace('.',',').replace('-0,0','0') or '0'
def n1(x,d=1):
    s=tr(round(x,d),d);return '0' if s in('-0','') else s
LAY={'gor':(.5,None,7),'ince':(.25,None,8),'giz':(.25,(2.4,1.2),8),'eks':(.18,(7,1.2,1.2,1.2),1),'olc':(.18,None,3),'tar':(.13,None,8),'cer':(.5,None,7),'yaz':(.18,None,7),'kes':(.7,(8,1.5,1.5,1.5),1)}
NOTE={'ALD':'Döküm: eğim 1,5°, belirtilmeyen iç radyüs R2, T6 ısıl işlem. İşlenmeyen yüzeyler Ra 12,5.','A60':'Kaynak veya talaşlı işlem sonrası T6. Doğal eloksal 10–15 µm.','A75':'Sert eloksal 25 µm. Kaynak yapılmaz.','CRM':'TIG kaynak, ER80S-D2 dolgu. Kaynak sonrası %100 görsel, kritik dikişlerde MT kontrol. Elektrostatik boya.','C42':'Islah 28–32 HRC. Muylular taşlama Ra 0,4.','C16':'Sementasyon 58–62 HRC, etkin derinlik 0,6–0,8 mm. Taşlanan yüzey Ra 0,4.','S235':'Elektrogalvaniz 8 µm.','S355':'Çapak alınır. Elektrostatik boya veya çinko kaplama.','X5':'Pasivasyon. Kaynak dolgusu ER308L.','X45':'Sürtünme kaynaklı sap, sert krom 5 µm. Oturma yüzeyi Ra 0,4.','GG':'Döküm sonrası gerilim giderme. Çalışma yüzeyi honlu.','C100':'60–64 HRC, taşlama Ra 0,2.','PP':'Enjeksiyon: eğim 1,5°, çekme payı %1,5. UV katkılı.','ABS':'Enjeksiyon: eğim 1°, çekme payı %0,5.','PA':'Enjeksiyon: eğim 1°, çekme payı %0,4.','PE':'Rotasyon veya şişirme kalıp. Sızdırmazlık testi 0,3 bar.','PC':'Enjeksiyon, çizilme önleyici kaplama.','EPDM':'Sertlik 60±5 Shore A.','NBR':'Sertlik 70±5 Shore A.','NR':'Sertlik 60±5 Shore A.','TI':'Dövme + T6. Pim deliği honlu Ra 0,4.','X30':'Gerilim giderme, 32–38 HRC. Düzlemsellik 0,05.','CUZ':'Talaşlı işlem, çapaksız.','PAP':'Kalıp kesim.','CU':'—','SPR':'Son gerilim giderme.'}
class Sheet:
    def __init__(s):s.p=[]
    def line(s,a,b,l='gor'):s.p.append(('L',l,[tuple(a),tuple(b)]))
    def poly(s,q,l='gor',c=False):s.p.append(('L',l,[tuple(x) for x in q]+([tuple(q[0])] if c else [])))
    def text(s,x,y,t,h=2.5,al='l',rot=0,b=0,bg=0):s.p.append(('T','yaz',x,y,str(t),h,al,rot,b,bg))
    def fill(s,q,l='olc'):s.p.append(('F',l,[tuple(x) for x in q]))
    def circ(s,x,y,r,l='gor'):s.poly([(x+r*math.cos(i/36*2*math.pi),y+r*math.sin(i/36*2*math.pi)) for i in range(37)],l)
    def arrow(s,p,d):
        d=np.array(d)/np.linalg.norm(d);n=np.array([-d[1],d[0]]);p=np.array(p);s.fill([p,p-d*2.4+n*.42,p-d*2.4-n*.42])
    def dim(s,a,b,off,t,vert=None):
        """a,b kagit mm; off: olcu cizgisi konumu (y yatay olcude, x dikeyde)"""
        if vert:
            for q in(a,b):s.line((q[0]+(.8 if off>q[0] else -.8),q[1]),(off+(1.2 if off>q[0] else -1.2),q[1]),'olc')
            y0,y1=sorted((a[1],b[1]));L=y1-y0
            if L>7:s.line((off,y0),(off,y1),'olc');s.arrow((off,y0),(0,-1));s.arrow((off,y1),(0,1));s.text(off-.9,(y0+y1)/2,t,2.6,'c',90)
            else:s.line((off,y0-5),(off,y1+5),'olc');s.arrow((off,y0),(0,1));s.arrow((off,y1),(0,-1));s.text(off-.9,y1+5.5,t,2.6,'l',90)
        else:
            for q in(a,b):s.line((q[0],q[1]+(.8 if off>q[1] else -.8)),(q[0],off+(1.2 if off>q[1] else -1.2)),'olc')
            x0,x1=sorted((a[0],b[0]));L=x1-x0
            if L>max(7,len(t)*1.5+1):s.line((x0,off),(x1,off),'olc');s.arrow((x0,off),(-1,0));s.arrow((x1,off),(1,0));s.text((x0+x1)/2,off+.9,t,2.6,'c')
            else:s.line((x0-5,off),(x1+5+len(t)*1.5,off),'olc');s.arrow((x0,off),(1,0));s.arrow((x1,off),(-1,0));s.text(x1+4,off+.9,t,2.6)
    def pdf(s,c):
        for q in s.p:
            if q[0]=='L':
                w,d,_=LAY[q[1]];c.setLineWidth(w*mm);c.setDash([x*mm for x in d] if d else []);c.setLineCap(1);c.setLineJoin(1);p=c.beginPath();p.moveTo(q[2][0][0]*mm,q[2][0][1]*mm)
                for x,y in q[2][1:]:p.lineTo(x*mm,y*mm)
                c.drawPath(p)
            elif q[0]=='F':
                p=c.beginPath();p.moveTo(q[2][0][0]*mm,q[2][0][1]*mm)
                for x,y in q[2][1:]:p.lineTo(x*mm,y*mm)
                p.close();c.drawPath(p,stroke=0,fill=1)
            else:
                _,_,x,y,t,h,al,rot,b,bg=q;f='DB' if b else 'D';fs=h*mm*1.33;c.saveState();c.translate(x*mm,y*mm);c.rotate(rot);w=pdfmetrics.stringWidth(t,f,fs);dx={'l':0,'c':-w/2,'r':-w}[al]
                if bg:c.setFillColorRGB(1,1,1);c.rect(dx-.3*mm,-.4*mm,w+.6*mm,h*1.25*mm,stroke=0,fill=1);c.setFillColorRGB(0,0,0)
                c.setFont(f,fs);c.drawString(dx,0,t);c.restoreState()
        c.showPage()
    def dxf(s,fn):
        d=ezdxf.new('R2010',setup=True);d.header['$INSUNITS']=4;d.styles.add('TR',font='DejaVuSansCondensed.ttf');m=d.modelspace()
        for k,(w,dash,col) in LAY.items():d.layers.add(k.upper(),color=col,lineweight=int({.13:13,.18:18,.25:25,.5:50,.7:70}[w]),linetype='CENTER' if k in('eks','kes') else 'HIDDEN' if k=='giz' else 'Continuous')
        for q in s.p:
            if q[0]=='L':m.add_lwpolyline(q[2],dxfattribs={'layer':q[1].upper(),'ltscale':.2})
            elif q[0]=='F':a=q[2];m.add_solid([a[0],a[1],a[2],a[2]],dxfattribs={'layer':q[1].upper()})
            else:
                from ezdxf.enums import TextEntityAlignment as TA
                m.add_text(q[4],height=q[5],rotation=q[7],dxfattribs={'layer':'YAZ','style':'TR'}).set_placement((q[2],q[3]),align={'l':TA.LEFT,'c':TA.CENTER,'r':TA.RIGHT}[q[6]])
        d.saveas(fn)
def edges_pl(sh,defl):
    o=[]
    if sh is None or sh.IsNull():return o
    e=TopExp_Explorer(sh,TopAbs_EDGE)
    while e.More():
        E=TopoDS.Edge_s(e.Current());e.Next()
        try:
            BRepLib.BuildCurves3d_s(E);a=BRepAdaptor_Curve(E)
            if a.GetType()==GeomAbs_Line:t=[a.FirstParameter(),a.LastParameter()];q=[a.Value(x) for x in t]
            else:
                g=GCPnts_QuasiUniformDeflection(a,defl)
                q=[g.Value(i+1) for i in range(g.NbPoints())] if g.IsDone() else [a.Value(x) for x in np.linspace(a.FirstParameter(),a.LastParameter(),12)]
            o.append(np.array([[p.X(),p.Y()] for p in q]))
        except Exception:pass
    return o
class TO(Exception):pass
def _al(*a):raise TO()
def hlr(s,d,x,defl,hidden=True,limit=25):
    pr=HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*d),gp_Dir(*x)));signal.signal(signal.SIGALRM,_al)
    a=HLRBRep_Algo();a.Add(s,0);a.Projector(pr);a.Update();a.Hide();h=HLRBRep_HLRToShape(a)
    v=edges_pl(h.VCompound(),defl)+edges_pl(h.OutLineVCompound(),defl);t=edges_pl(h.Rg1LineVCompound(),defl)
    return v,t,(edges_pl(h.HCompound(),defl)+edges_pl(h.OutLineHCompound(),defl) if hidden else [])
def polyhlr(s,d,x,defl,hidden=False):
    for dd in(max(defl*2,.1),.23,.4,.07,.8):
        try:
            BRepTools.Clean_s(s);BRepMesh_IncrementalMesh(s,dd,False,.35,True);return polyhlr1(s,d,x,defl)
        except TO:raise
        except Exception as e:er=e
    raise er
def polyhlr1(s,d,x,defl):
    pr=HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*d),gp_Dir(*x)));a=HLRBRep_PolyAlgo();a.Load(s);a.Projector(pr);a.Update();h=HLRBRep_PolyHLRToShape();h.Update(a)
    return edges_pl(h.VCompound(),defl)+edges_pl(h.OutLineVCompound(),defl),edges_pl(h.Rg1LineVCompound(),defl),[]
def nfaces(s):
    e=TopExp_Explorer(s,TopAbs_FACE);n=0
    while e.More():n+=1;e.Next()
    return n
def view(s,d,x,defl,hidden,poly):
    return (polyhlr if poly else hlr)(s,d,x,defl,hidden)
def cylinders(s):
    """tam/silindirik yuzeyler: merkez, eksen, yaricap, ic/dis, aralik"""
    C=[];e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face_s(e.Current());e.Next();a=BRepAdaptor_Surface(f)
        if a.GetType()!=GeomAbs_Cylinder:continue
        c=a.Cylinder();ax=c.Axis();o=np.array([ax.Location().X(),ax.Location().Y(),ax.Location().Z()]);d=np.array([ax.Direction().X(),ax.Direction().Y(),ax.Direction().Z()]);r=c.Radius()
        u=abs(a.LastUParameter()-a.FirstUParameter());v0,v1=a.FirstVParameter(),a.LastVParameter()
        inn=(f.Orientation()==TopAbs_REVERSED)==c.Position().Direct()
        if d[np.argmax(abs(d))]<0:d=-d;v0,v1=-v1,-v0
        z0=o@d;o=o-d*z0;v0+=z0;v1+=z0
        for q in C:
            if q['in']==inn and abs(q['r']-r)<.01 and abs(q['d']@d)>.9999 and np.linalg.norm(q['o']-o)<.02 and v0<=q['v'][1]+.6 and v1>=q['v'][0]-.6:
                k=(v1-v0);q['a']+=u*k;q['v']=[min(q['v'][0],v0),max(q['v'][1],v1)];break
        else:C.append(dict(o=o,d=d,r=r,a=u*(v1-v0),v=[v0,v1]));C[-1]['in']=inn
    return [q for q in C if q['a']>.6*2*math.pi*(q['v'][1]-q['v'][0]) and q['v'][1]-q['v'][0]>.3]
def main_axes(p,s):
    """cizim cercevesi: satirlar X,Y,Z (Z izleyiciye)"""
    best=None
    for o in p['g']:
        try:
            t={'ext':ext,'rev':rev,'prim':prim}.get(o['op'])
            v=abs(vol(t(o,{}))) if t else abs(vol(tube(o,{},0) if o['op']=='tube' else loft(o,{})))
        except Exception:v=0
        if best is None or v>best[0]:best=(v,o)
    o=best[1];M=np.array(o['M']).reshape(4,4).T[:3,:3]
    if o['op']=='rev':
        d=M@np.array(o['dir'],float);d=d/1.0;d/=np.linalg.norm(d);d=d if d[np.argmax(abs(d))]>0 else -d;Z=np.array([0,0,1.]) if abs(d[2])<.7 else np.array([1.,0,0]) if abs(d[0])<.7 else np.array([0,1.,0]);Z=Z-d*(Z@d);Z/=np.linalg.norm(Z);return 'rev',np.array([d,np.cross(Z,d),Z]),o
    if o['op']=='ext':
        n=M@np.array([0,0,1.]);n/=np.linalg.norm(n);b=np.array([[a,b,0] for a,b in o['pts']])@M.T;c=b-b.mean(0)
        best=None
        for q in list(np.diff(np.vstack([b,b[:1]]),axis=0)):
            q=q-n*(q@n);l=np.linalg.norm(q)
            if l<1e-5:continue
            x=q/l;y=np.cross(n,x);A,B=np.ptp(c@x),np.ptp(c@y)
            if best is None or A*B<best[0]-1e-12:best=(A*B,x if A>=B else y)
        x=best[1];x=x if x[np.argmax(abs(x))]>0 else -x
        if abs(abs(n[2])-1)<1e-6 and max(abs(x[:2]))<.97 and len(o['pts'])>14:x=np.array([1.,0,0])
        return 'ext',np.array([x,np.cross(n,x),n]),o
    if (p['no'][:3] in('601',)):
        d=np.array([-math.sin(.48),math.cos(.48),0]);Z=np.array([0,0,1.]);return o['op'],np.array([d,np.cross(Z,d),Z]),o
    return o['op'],np.eye(3),o
SC=[10,5,4,3,2,1,.5,.4,.2,.1,.05]
def sname(k):return f'{k:g}:1' if k>=1 else f'1:{1/k:g}'
def wrap(t,n):
    o=[];l=''
    for w in t.split():
        if len(l)+len(w)+1>n:o.append(l);l=w
        else:l=(l+' '+w).strip()
    return o+[l]
def hole_info(h,feat,Hw,fits,R):
    """delik aciklamasi"""
    dia=2*h['r'];best=None
    for f in feat:
        q=R@np.array(f['p']);dd=q-h['o3'];off=np.linalg.norm(dd-h['d']*(dd@h['d']))
        if off>.4:continue
        if f['t']=='tap' and abs(fin.TAP[f['d']]-dia)<.05:return f"M{f['d']:g}–6H",f"{n1(f['L']*1)} diş"
        if f['t']=='hole' and abs(f['d']-dia)<.05:return f"Ø{n1(dia)} H13",f"M{f['m']:g} geçiş"
        if f['t']=='cb' and abs(f['d']-dia)<.05:best=(f"Ø{n1(dia)}","havşa/yuva")
    if best:return best
    for (o,d,r,inn,tol,why) in fits:
        if inn and abs(r*2-dia)<.25:
            dd=o-h['w'];
            if np.linalg.norm(dd-d*(dd@d))<.4 and abs(d@h['dw'])>.999:return f"Ø{n1(dia,2)} {tol}",why
    return f"Ø{n1(dia,2)}",''
def draw(no):
    p=PT[fin.IX[no]];s=fin.load(no,'cad');feat=FEAT.get(no,[]);kind,R,mo=main_axes(p,s)
    T=gp_Trsf();T.SetValues(*np.hstack([R,np.zeros((3,1))]).ravel());s=BRepBuilderAPI_Transform(s,T,True).Shape()
    b=bbox(s);S0,S1=b;D=S1-S0;V=abs(vol(s));nf=nfaces(s)
    cyl=cylinders(s)
    for h in cyl:h['o3']=h['o']+h['d']*h['v'][0];h['w']=np.linalg.norm(1)*0+R.T@h['o3'];h['dw']=R.T@h['d']
    A0=fin.A34(p['at'][0]);
    for h in cyl:h['w']=A0[:,:3]@h['w']+A0[:,3];h['dw']=A0[:,:3]@h['dw']
    AW,AH=236,205;gx,gy=30,26
    if kind=='rev' and any(abs(h['d'][0])<.99 for h in cyl):gy=26+6*min(9,len({round(z,1) for h in cyl if abs(h['d'][0])>.999 for z in h['v']}))
    k=next((q for q in SC if D[0]*q+D[2]*q+gx+22<=AW and D[1]*q+D[2]*q+gy+20<=AH),SC[-1])
    sh=Sheet();defl=.12/k if k<1 else .05
    poly=FORCE or nf>170 or 'birlesik' in str(NOTES.get(no,{})) or kind in('loft','tube') and nf>40
    # kesit gerekli mi
    ic=[h for h in cyl if h['in']]
    sec=(kind=='rev' and (ic or NOTES.get(no,{}).get('kabuk'))) or (kind=='ext' and any(h for h in ic if abs(h['d'][0])>.99)) and nf<170
    w,hh,dp=D*k;X0=25+(AW-(w+dp+gx))/2+6;Yt=282-(AH-(hh+dp+gy))/2-8;Fx,Fy=X0,Yt-hh   # on gorunus sol alt
    Lx,Ly=Fx+w+gx,Fy;Tx,Ty=Fx,Fy-gy-dp
    VF,VL,VT=(Fx,Fy),(Lx,Ly),(Tx,Ty)
    SV,SF=tess(s,max(.2,.3/k));DR={}
    def sil(ax,org,mn): # siluet denetimi: eksik dis hatti agdan tamamla
        try:
            q=np.column_stack(ax)[SF];a=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,2,0]-q[:,0,0])*(q[:,1,1]-q[:,0,1]);q=q[abs(a)>1e-4]
            U=unary_union([Polygon(t).buffer(.02,join_style=2) for t in q]).simplify(.08/k);B=U.boundary;L=[LineString(x) for x in DR.get(id(org),[]) if len(x)>1]
            cv=B.intersection(unary_union(L).buffer(.7/k)).length/B.length if L else 0;COV.append(round(cv,2))
            if cv<.93:
                M=B.difference(unary_union(L).buffer(.5/k)) if L else B
                for g in getattr(M,'geoms',[M]):
                    if g.length*k>.6:sh.poly((np.array(g.coords)-mn)*k+org,'gor')
        except Exception as ex:COV.append(-1)
    COV=[]
    def put(v,org,mn,lay):
        if lay=='gor':DR.setdefault(id(org),[]).extend(v)
        hi=mn+np.array([D[0] if org is not VL else D[2],D[2] if org is VT else D[1]])+.3;lo=mn-.3
        for q in v:
            if len(q)<2 or np.ptp(q,0).max()*k<=.05:continue
            ok=((q>=lo)&(q<=hi)).all(1);i=0
            while i<len(q): # HLR artigi: parca sinirinin disina tasan cizgiyi at
                j=i
                while j<len(q) and ok[j]:j+=1
                if j-i>1:sh.poly((q[i:j]-mn)*k+org,lay)
                i=j+1
    body=s;cz=None
    if sec:
        ax0=[h for h in ic if abs(h['d'][0])>.99] or None;cz=(ax0[0]['o'][2] if ax0 else (S0[2]+S1[2])/2)
        bx=BRepPrimAPI_MakeBox(gp_Pnt(S0[0]-5,S0[1]-5,cz),gp_Pnt(S1[0]+5,S1[1]+5,S1[2]+5)).Shape();c=BRepAlgoAPI_Cut(s,bx).Shape()
        if valid(c) and vol(c)>0:body=c
        else:sec=False
    hid=nf<90 and not poly
    v,t,h_=view(body,(0,0,1),(1,0,0),defl,hid and not sec,poly);mn=np.array([S0[0],S0[1]]);put(t,(Fx,Fy),mn,'ince');put(h_,(Fx,Fy),mn,'giz');put(v,VF,mn,'gor')
    if not sec:sil((SV[:,0],SV[:,1]),VF,mn)
    if sec:
        pl=BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(0,0,cz),gp_Dir(0,0,1)),S0[0]-9,S1[0]+9,S0[1]-9,S1[1]+9).Face()
        try:
            cm=BRepAlgoAPI_Common(pl,s).Shape();e=TopExp_Explorer(cm,TopAbs_FACE);PG=[]
            while e.More():
                f=TopoDS.Face_s(e.Current());e.Next();ow=BRepTools.OuterWire_s(f);R_=[]
                we=TopExp_Explorer(f,TopAbs_WIRE);outer=None
                while we.More():
                    wr=TopoDS.Wire_s(we.Current());we.Next();x=BRepTools_WireExplorer(wr);q=[]
                    while x.More():
                        E=x.Current();a=BRepAdaptor_Curve(E);n=2 if a.GetType()==GeomAbs_Line else 16;ts=np.linspace(a.FirstParameter(),a.LastParameter(),n);qq=[a.Value(z) for z in ts]
                        if E.Orientation()==TopAbs_REVERSED:qq=qq[::-1]
                        q+=[(z.X(),z.Y()) for z in qq[:-1]];x.Next()
                    if len(q)>2:
                        if wr.IsSame(ow):outer=q
                        else:R_.append(q)
                if outer:PG.append(Polygon(outer,R_).buffer(0))
            U=unary_union(PG);st=2.6/k;x0,y0,x1,y1=U.bounds;c0=y0-(x1-x0)
            while c0<y1:
                g=U.intersection(LineString([(x0,c0),(x1,c0+x1-x0)]));c0+=st*1.414
                for l in getattr(g,'geoms',[g]):
                    if l.geom_type=='LineString' and l.length>.2/k:put([np.array(l.coords)],(Fx,Fy),mn,'tar')
        except Exception as ex:pass
        sh.text(Fx+w/2,Fy+hh+(16 if kind=='rev' else 5),f'KESİT A–A',3,'c',b=1)
    # soldan gorunus (sagda) ve ustten gorunus (altta)
    v,t,h_=view(s,(-1,0,0),(0,0,1),defl,hid,poly);mnL=np.array([S0[2],S0[1]]);v,t,h_=[[q for q in g] for g in(v,t,h_)];put(t,VL,mnL,'ince');put(h_,VL,mnL,'giz');put(v,VL,mnL,'gor');sil((SV[:,2],SV[:,1]),VL,mnL)
    showT=not(kind=='rev' and len([h for h in cyl if abs(h['d'][0])<.99])==0)
    if showT:v,t,h_=view(s,(0,1,0),(1,0,0),defl,hid,poly);mnT=np.array([S0[0],-S1[2]]);put(t,VT,mnT,'ince');put(h_,VT,mnT,'giz');put(v,VT,mnT,'gor');sil((SV[:,0],-SV[:,2]),VT,mnT)
    if sec:
        xa=Lx+(cz-S0[2])*k;sh.line((xa,Ly-6),(xa,Ly+hh+6),'kes')
        for y in(Ly-6,Ly+hh+6):sh.line((xa,y),(xa-5,y),'olc');sh.arrow((xa-5,y),(-1,0));sh.text(xa-6,y+1,'A',3.2,'r',b=1)
    # izometrik
    q=np.array([1,1,1.])/3**.5;vi,ti,_=view(s,(q[0],q[1],q[2]),(1/2**.5,0,-1/2**.5),defl*1.6,False,True if nf>60 or poly else False)
    al=np.vstack(vi) if vi else np.zeros((1,2));i0,i1=al.min(0),al.max(0);ki=min(100/max(i1[0]-i0[0],1e-3),62/max(i1[1]-i0[1],1e-3));org=np.array([345,246])-(i0+i1)/2*ki
    for q in vi:sh.poly(q*ki+org,'ince')
    try:
        X_,Y_=(SV[:,0]-SV[:,2])/2**.5,(-SV[:,0]+2*SV[:,1]-SV[:,2])/6**.5;q_=np.column_stack([X_,Y_])[SF];a=(q_[:,1,0]-q_[:,0,0])*(q_[:,2,1]-q_[:,0,1])-(q_[:,2,0]-q_[:,0,0])*(q_[:,1,1]-q_[:,0,1])
        B=unary_union([Polygon(t).buffer(.02,join_style=2) for t in q_[abs(a)>1e-4]]).simplify(.1/ki).boundary;Lu=unary_union([LineString(x) for x in vi if len(x)>1]).buffer(.6/ki)
        if B.intersection(Lu).length<.95*B.length:
            M=B.difference(Lu)
            for g in getattr(M,'geoms',[M]):
                if g.length*ki>.6:sh.poly(np.array(g.coords)*ki+org,'ince')
    except Exception:pass
    # eksenler ve delikler
    H=[];ux=set()
    for h in sorted(ic,key=lambda h:(-abs(h['d'][2]),-abs(h['d'][1]),round(h['o3'][0],1),round(h['o3'][1],1))):
        a=int(np.argmax(abs(h['d'])));al_=abs(h['d'][a])>.999
        if kind=='rev' and a==0 and al_ and np.linalg.norm((h['o']-np.array([0,(S0[1]+S1[1])/2,(S0[2]+S1[2])/2]))[1:])<.3:continue
        H.append((h,a,al_))
    rows=[]
    for i,(h,a,al_) in enumerate(H):
        o=h['o3'];L=h['v'][1]-h['v'][0];d_,why=hole_info(h,feat,None,FITS,R);nm=chr(65+min(a if al_ else 3,3)) if False else str(i+1);r=h['r']*k
        if al_ and i<36:
            c={2:(Fx+(o[0]-S0[0])*k,Fy+(o[1]-S0[1])*k),0:(Lx+(o[2]-S0[2])*k,Ly+(o[1]-S0[1])*k),1:(Tx+(o[0]-S0[0])*k,Ty+(S1[2]-o[2])*k)}[a]
            if not(a==1 and not showT) and not(a==2 and sec):
                e_=r+1.6;sh.line((c[0]-e_,c[1]),(c[0]+e_,c[1]),'eks');sh.line((c[0],c[1]-e_),(c[0],c[1]+e_),'eks')
                if (key:=(a,round(c[0]),round(c[1]))) not in ux:sh.text(c[0]+r*.72+.7,c[1]+r*.72+.5,nm,2.3,b=1,bg=1)
                else:sh.text(c[0]+r*.72+.7,c[1]-r*.72-2.6,nm,2.3,b=1,bg=1)
                ux.add(key)
        co=[n1(o[0]-S0[0]),n1(o[1]-S0[1]),n1(o[2]-S0[2])]
        if al_:co[a]='–'
        rows.append([nm,d_,why or ('delik' if al_ else 'eğik eksen'),n1(L),*co])
    # tekrarlayan satirlari birlestir
    # olculer
    if kind=='rev':
        cyy=(S0[1]+S1[1])/2;yc=Fy+(cyy-S0[1])*k;sh.line((Fx-4,yc),(Fx+w+4,yc),'eks');zc=Lx+dp/2;sh.line((zc-dp/2-3,yc),(zc+dp/2+3,yc),'eks');sh.line((zc,yc-hh/2-3),(zc,yc+hh/2+3),'eks')
        co=[h for h in cyl if abs(h['d'][0])>.999 and np.hypot(h['o'][1]-cyy,h['o'][2]-(S0[2]+S1[2])/2)<.3]
        seen=[];nl=nr=0
        for h in sorted(co,key=lambda h:h['r']):
            if any(abs(h['r']-q)<.05 for q in seen) or len(seen)>7:continue
            seen.append(h['r']);t='Ø'+n1(2*h['r'],2)
            for (o,d,r,inn,tol,why) in FITS:
                dd=o-h['w']
                if inn==h['in'] and abs(r-h['r'])<.13 and np.linalg.norm(dd-d*(dd@d))<.4 and abs(d@h['dw'])>.999 and -1<=(1):t+=' '+tol;break
            xm=((h['v'][0]+h['v'][1])/2-S0[0])*k+Fx;left=xm<Fx+w/2
            ya,yb=yc-h['r']*k,yc+h['r']*k
            if left:nl+=1;xo=Fx-6-6.5*(nl-1)
            else:nr+=1;xo=Fx+w+6+6.5*(nr-1) if nr<4 else Fx-6-6.5*nl;nl+=(nr>=4)
            xe=((h['v'][0] if left else h['v'][1])-S0[0])*k+Fx;sh.dim((xe,ya),(xe,yb),xo,t,True)
        xs=sorted({round(z,1) for h in co for z in h['v']}|{round(S0[0],1),round(S1[0],1)});xx=[xs[0]]
        for z in xs[1:]:
            if z-xx[-1]>.25:xx.append(z)
        xx=xx[:1]+xx[1:][-9:];lv=0
        for z in xx[1:]:lv+=1;sh.dim((Fx+(xx[0]-S0[0])*k,Fy),(Fx+(z-S0[0])*k,Fy),Fy-7-6*(lv-1),n1(z-xx[0]))
        if D[1]-2*max([h['r'] for h in co if not h['in']]+[0])>.2:sh.dim((Lx,Ly+hh),(Lx,Ly),Lx+dp+8,'Ø'+n1(D[1]) if mo['seg']>6 else n1(D[1]),True)
        if mo['seg']<=6:sh.dim((Lx,Ly),(Lx+dp,Ly),Ly-8,n1(D[2]))
    else:
        sh.dim((Fx,Fy),(Fx+w,Fy),Fy-9,n1(D[0]));sh.dim((Fx,Fy),(Fx,Fy+hh),Fx-9,n1(D[1]),True);sh.dim((Lx,Ly),(Lx+dp,Ly),Ly-9,n1(D[2]))
        if kind=='ext':
            # datum
            sh.text(Fx-3,Fy-5,'0',2.3,'r')
    # yan tablolar
    y=208;xT=292
    def table(title,cols,rws,wd):
        nonlocal y
        sh.text(xT,y,title,2.6,b=1);y-=2;W_=sum(wd);n=0
        for r in [cols]+rws:
            if y<76:sh.text(xT,y-3.4,f'… {len(rws)-n+1} satır daha STEP modelinde',2.1);y-=5;return
            x=xT
            for c,wq in zip(r,wd):sh.text(x+.8,y-3.4,c,2.05,b=n==0);x+=wq
            y-=4.4;sh.line((xT,y),(xT+W_,y),'ince' if n==0 else 'tar');n+=1
        y-=6
    g=re.search(r'Z(\d+)(?:/\d+)?, m([\d,]+)',p['s'])
    if g or 'dişli' in p['n'].lower() and re.search(r'Z(\d+)',p['s']) and '520' not in p['s'] and kind=='ext':
        z=int(g[1]) if g else int(re.search(r'Z(\d+)',p['s'])[1]);m_=float(g[2].replace(',','.')) if g else round(max(D[0],D[1])/(z+1.9),2)
        table('Dişli verisi',['Büyüklük','Değer'],[['Diş sayısı z',str(z)],['Modül m',n1(m_,2)],['Kavrama açısı','20°'],['Bölüm dairesi',f'Ø{n1(z*m_,2)}'],['Diş üstü dairesi',f'Ø{n1((z+2)*m_,2)} h9'],['Kalite','ISO 1328 – 6'],['Profil','Evolvent. Çizim temsilîdir.']],[40,60])
    if '520' in p['s'] and 'Z' in p['s']:table('Zincir dişlisi verisi',['Büyüklük','Değer'],[['Zincir','520, adım 15,875'],['Diş sayısı',re.search(r'Z(\d+)',p['s'])[1]],['Makara çapı','Ø10,2'],['Diş profili','ISO 606. Çizim temsilîdir.']],[40,60])
    tb=[o for o in p['g'] if o['op']=='tube']
    if kind=='tube' and tb:
        o=tb[0];M=np.array(o['M']).reshape(4,4).T;c=[R@(M[:3,:3]@np.array(q)+M[:3,3])*1000-S0 for q in o['ctrl']];r=o['r'];Lg=sum(np.linalg.norm(np.array(a)-np.array(b)) for a,b in zip(o['pts'],o['pts'][1:]))*1000
        if len(c)<=14:
            rr=(max(r) if isinstance(r,list) else r)*2000;table(f"Eksen noktaları (Ø{n1(rr)}{'×'+n1(p['w']*1000) if p['w'] else ''}, açınım {n1(Lg,0)})",['No','X','Y','Z'],[[str(i+1),*[n1(z) for z in q]] for i,q in enumerate(c)],[14,28,28,28])
        elif 'yay' in p['n'].lower() or len(c)>30:
            P_=np.array(c);table('Yay verisi',['Büyüklük','Değer'],[['Tel çapı','Ø'+n1(2000*(r if not isinstance(r,list) else r[0]))],['Dış çap','Ø'+n1(sorted(D)[1] if max(D)>sorted(D)[1] else D[1])],['Serbest boy',n1(max(D))],['Açınım boyu',n1(Lg,0)]],[40,60])
    if rows:table('Delik çizelgesi (0 = ön görünüş sol alt)',['No','Ölçü','Açıklama','Boy','X','Y','Z'],rows[:36],[8,23,31,11,13,13,13])
    # notlar
    ny=53;sh.text(25,ny,'Notlar',2.8,b=1)
    N=['Belirtilmeyen toleranslar ISO 2768-mK. Kenarlar 0,3–0,5 mm kırılır (ISO 13715).',NOTE.get(p['m'],'—')]
    if p['w'] and kind in('loft','tube','rev'):N.append(f"Et kalınlığı {n1(p['w']*1000,2)} mm."+(' Modelde dolu gösterilmiştir.' if NOTES.get(no,{}).get('dolu') else ''))
    if kind=='loft':N.append('Serbest yüzeyler STEP modelinden alınır. Yüzey profili 0,5 mm (plastikte 1 mm).')
    rt=mo.get('rt')
    if rt and kind=='ext':N.append(f"Dış hat köşe radyüsü R{n1(rt['r']*1000)} (kısa kenarlarda azalır).")
    if NOTES.get(no,{}).get('pah') and kind=='ext':N.append(f"Pahlar {n1(NOTES[no]['pah'])}×45°.")
    if len(p['at'])>1:N.append(f"Araç başına {len(p['at'])} adet.")
    y2=ny-4.6
    for i,t in enumerate(N):
        for j,l in enumerate(wrap(t,104)):
            if y2>11.5:sh.text(25,y2,(f'{i+1}. ' if j==0 else '    ')+l,2.25);y2-=3.9
    # cerceve ve antet
    sh.poly([(20,10),(410,10),(410,287),(20,287)],'cer',True);x0,x1,yb=215,410,10
    sh.poly([(x0,yb),(x1,yb),(x1,yb+52),(x0,yb+52)],'cer',True)
    for yy in(8,16,24,38):sh.line((x0,yb+yy),(x1,yb+yy),'ince')
    def cell(x,y,lab,val,h=2.7,b=0):sh.text(x+1.2,y+5.1,lab,1.7);sh.text(x+1.2,y+1.5,val,h,b=b)
    sh.text(x0+2,yb+45.4,'KONSEPT TASARIM. İMALAT ONAYI YOKTUR.',3.3,b=1);sh.text(x0+2,yb+40.4,'Dayanım, tolerans ve uygunluk bağımsız mühendislik doğrulaması ister.',2.1)
    sh.text(x0+2,yb+33.6,'Parça adı',1.7);nm=p['n'];sh.text(x0+2,yb+27,nm,4.6 if len(nm)<28 else 3.6,b=1);sh.line((x0+130,yb),(x0+130,yb+38),'ince');sh.text(x0+132,yb+33.6,'Resim no',1.7);sh.text(x0+132,yb+27,'BZK-'+p['no'],5,b=1)
    mt=f"{p['mt']}";cell(x0,yb+16,'Malzeme',mt);cell(x0+130,yb+16,'Kütle',(lambda g:n1(g/1000,3)+' kg' if g>=1000 else n1(g,1)+' g')(1000*(p['kgo'] if p['kgo'] is not None else V*1e-9*p['rho'] if not NOTES.get(no,{}).get('dolu') and not(p['w'] and kind in('ext','rev')) else p['kg'])));cell(x0+162,yb+16,'Adet',len(p['at']))
    cell(x0,yb+8,'Sistem › Alt grup',f"{p['sys']} › {p['sub']}",2.4);cell(x0+130,yb+8,'Ölçek',sname(k)+(' (iz. ölçeksiz)'));cell(x0,yb,'Ürün','Bozkır 250',2.4);cell(x0+42,yb,'Genel tolerans','ISO 2768-mK',2.4);cell(x0+80,yb,'Çizim','Claude',2.4);cell(x0+104,yb,'Onay','—',2.4);cell(x0+130,yb,'Tarih',DATE,2.4);cell(x0+155,yb,'Rev.','A',2.4);cell(x0+168,yb,'Boyut','A3',2.4)
    for xx in(42,80,104,155,168):sh.line((x0+xx,yb),(x0+xx,yb+8),'ince')
    sh.line((x0+162,yb+16),(x0+162,yb+24),'ince')
    # 1. aci simgesi
    cx,cy=402,yb+4;sh.circ(cx+2,cy,2.6,'ince');sh.circ(cx+2,cy,1.3,'ince');sh.poly([(cx-9,cy-1.3),(cx-3,cy-2.6),(cx-3,cy+2.6),(cx-9,cy+1.3)],'ince',True)
    return sh,dict(no=no,k=k,kind=kind,poly=bool(poly),D=D.round(2).tolist(),holes=len(rows),sec=bool(sec),V=V,cov=COV)
FEAT={};NOTES={};FITS=[];FORCE=False
def init():
    global FEAT,NOTES,FITS
    FEAT=json.load(open(W+'features.json'));NOTES={r['no']:r.get('notes',{}) for r in json.load(open(W+'solids.json'))}
    for p in PT:
        k=(p['key'] or '')[:1]
        if k not in('r','s'):continue
        prof=[q for o in p['g'] if o['op']=='rev' for q in o['prof']];ri=min(q[0] for q in prof)*1000;ro=max(q[0] for q in prof)*1000
        for a in p['at']:
            A=fin.A34(a);d=A[:,1]
            FITS.append((A[:,3],d,ro,True,'N7' if k=='r' else 'H8',f"{p['s'].split(',')[0]} yuvası" if k=='r' else 'keçe yuvası'));FITS.append((A[:,3],d,ri,False,'k6' if k=='r' else 'h8','' ))
    for p in PT:   # burc, pim, mil
        if not p['g'] or (p['key'] or '')[:1] in('b','n','r','s','c') or not all(o['op']=='rev' for o in p['g']) or p['m'] in fin.SOFT-{'PTFE'}:continue
        for o in p['g'][:3]:
            M=np.array(o['M']).reshape(4,4).T
            pr=np.array(o['prof'])*1000
            for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
                if abs(r0-r1)<1e-6 and r0>2 and abs(h0-h1)>2:
                    for a in p['at'][:4]:
                        A=fin.A34(a);d=A[:,:3]@(M[:3,:3]@np.array(o['dir']));c=A[:,:3]@((M[:3,:3]@np.array(o['p'])+M[:3,3])*1000)+A[:,3];bush=p['m'] in('PTFE','CUZ','C100') or 'burc' in p['n'].lower() or 'gömle' in p['n'].lower()
                        FITS.append((c,d/np.linalg.norm(d),r0,True,'H7',p['n'][:20]))
def one(no):
    t=time.time()
    try:
        sh,i=draw(no);c=canvas.Canvas(f'{W}pdf/{no}.pdf',pagesize=(420*mm,297*mm));p=PT[fin.IX[no]];c.setTitle(f"BZK-{no} {p['n']}");sh.pdf(c);c.save();sh.dxf(f'{W}dxf/{no}.dxf');i['dt']=round(time.time()-t,1);return i
    except Exception as e:
        import traceback;return dict(no=no,err=traceback.format_exc()[-400:],dt=round(time.time()-t,1))
if __name__=='__main__':
    for d in('pdf','dxf'):os.makedirs(W+d,exist_ok=True)
    L=sys.argv[1:] or [p['no'] for p in PT if p['t']=='İmalat'];init()
    import multiprocessing as mp
    from concurrent.futures import ThreadPoolExecutor
    def ch(n,p,q):
        global FORCE;FORCE=p;q.put(one(n))
    def guard(n):
        fn=f'{W}pdf/{n}.pdf';js=f'{W}pdf/{n}.json'
        if len(sys.argv)<2 and os.path.exists(js) and os.path.getmtime(js)>os.path.getmtime(f'{W}cad/{n}.brep'):return json.load(open(js))
        for f in(False,True):
            q=mp.get_context('fork').Queue();p=mp.get_context('fork').Process(target=ch,args=(n,f,q));p.start()
            try:
                r=q.get(timeout=45 if not f else 90);p.join()
                if 'err' not in r:json.dump(r,open(js,'w'));return r
            except Exception:r=dict(no=n,err='zaman asimi',dt=99);p.kill();p.join()
        return r
    with ThreadPoolExecutor(2) as Q:R=list(Q.map(guard,L))
    json.dump(R,open(W+('drawings.json' if len(sys.argv)<2 else 'dtest.json'),'w'));print(len(R),'resim, hata',[(r['no'],r['err']) for r in R if 'err' in r][:8]);print('yavas',sorted([(r['dt'],r['no']) for r in R])[-5:])
