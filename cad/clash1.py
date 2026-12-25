"""Secili parcalarin tum komsulariyla cakismasi: clash1.py no no ..."""
import sys,json,numpy as np
from clash import *
sel=set(sys.argv[1:]);bb=json.load(open('work/bb.json')) if False else None
C={}
def ms(no):
    if no not in C:
        r=None
        for s in solids(load(no)):
            x=man(*tess(s))
            if x is not None:r=x if r is None else r+x
        C[no]=r
    return C[no]
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def box(no):
    f=f'work/raw/{no}.brep';k=no+str(os.path.getmtime(f))
    if k in BB:return np.array(BB[k][0]),np.array(BB[k][1])
    b=Bnd_Box();BRepBndLib.Add_s(load(no),b,False);v=b.Get();BB[k]=(v[:3],v[3:]);return np.array(v[:3]),np.array(v[3:])
import os
BB=json.load(open('work/bb.json')) if os.path.exists('work/bb.json') else {}
I=[]
for p in PT:
    lo,hi=box(p['no'])
    for a in p['at']:
        A=np.array(a).reshape(4,4).T[:3].copy();A[:,3]*=1000;c=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])@A[:,:3].T+A[:,3];I.append((p,A,c.min(0),c.max(0)))
json.dump(BB,open('work/bb.json','w'));print('kutular',flush=True)
R={}
for p,A,l,h in I:
    if p['no'] not in sel:continue
    for q,B,l2,h2 in I:
        if q is p or (l2>h-.05).any() or (h2<l+.05).any():continue
        if q['no'] in sel and q['no']<p['no']:continue
        x,y=ms(p['no']),ms(q['no'])
        if x is None or y is None:continue
        v=(x.transform(A)^y.transform(B)).volume()
        if v>5:k=(p['no'],q['no']);R[k]=max(R.get(k,0),v)
N={p['no']:p['n'] for p in PT}
for (a,b),v in sorted(R.items(),key=lambda t:-t[1]):print(a,N[a],'×',b,N[b],round(v,1))
