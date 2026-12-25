"""STEP (parca + sistem montaji), birlesik PDF ve DXF paketleri."""
import json,os,re,sys,zipfile,importlib
from solid import *
fin=importlib.import_module('02_finish')
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.Interface import Interface_Static
from pypdf import PdfWriter,PdfReader
from multiprocessing import Pool
W='work/';PT=fin.PT;OUT='work/cikti/'
TR=str.maketrans('çğıöşüÇĞİÖŞÜ','cgiosuCGIOSU');slug=lambda t:re.sub(r'[^A-Za-z0-9]+','_',t.translate(TR)).strip('_')
SY=[];[SY.append(p['sys']) for p in PT if p['sys'] not in SY]
def step(a):
    fn,items=a;w=STEPControl_Writer();Interface_Static.SetCVal_s('write.step.schema','AP214IS');Interface_Static.SetCVal_s('write.step.unit','MM');Interface_Static.SetCVal_s('write.step.product.name',os.path.basename(fn)[:-5]);s=[]
    for no,ms in items:
        b=fin.load(no,'cad')
        if ms is None:s.append(b)
        else:s+=[fin.tr(b,fin.A34(m)) for m in ms]
    w.Transfer(s[0] if len(s)==1 else compound(s),STEPControl_AsIs);w.Write(fn);return os.path.getsize(fn)
if __name__=='__main__':
    T=[]
    for i,sy in enumerate(SY):
        d=f"{OUT}{i+1:02d}_{slug(sy)}/";os.makedirs(d+'step',exist_ok=True);ps=[p for p in PT if p['sys']==sy]
        T+=[(f"{d}step/BZK-{p['no']}_{slug(p['n'])}.step",[(p['no'],None)]) for p in ps];T.append((f"{d}BZK-{i+1:02d}_montaj.step",[(p['no'],p['at']) for p in ps]))
        w=PdfWriter()
        for p in ps:
            f=f"{W}pdf/{p['no']}.pdf"
            if os.path.exists(f) and p['t']=='İmalat':n=len(w.pages);w.append(PdfReader(f),import_outline=False);w.add_outline_item(f"{p['no']} {p['n']}",n)
        w.compress_identical_objects();w.write(f"{d}{i+1:02d}_teknik_resimler.pdf")
        with zipfile.ZipFile(f"{d}{i+1:02d}_dxf.zip",'w',zipfile.ZIP_DEFLATED) as z:
            for p in ps:
                if p['t']=='İmalat':z.write(f"{W}dxf/{p['no']}.dxf",f"BZK-{p['no']}_{slug(p['n'])}.dxf")
    T=[t for t in T if not os.path.exists(t[0])]
    with Pool(2) as Q:sz=Q.map(step,T,chunksize=4)
    print('step',len(T),round(sum(sz)/1e6,1),'MB')
