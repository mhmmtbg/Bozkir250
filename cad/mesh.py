"""Kaba manifold onbellegi (work/mesh/*.npz)"""
from clash import *
import os
os.makedirs('work/mesh',exist_ok=True)
def ms(no,d=.5,src='raw'):
    f=f'work/{src}/{no}.brep';c=f'work/mesh/{src}_{no}_{int(os.path.getmtime(f))}{'' if d>.2 else '_i'}.npz'
    if not os.path.exists(c):
        s=TopoDS_Shape();BRepTools.Read_s(s,f,BRep_Builder());a={}
        for i,q in enumerate(solids(s)):v,k=tess(q,d);a[f'v{i}']=v;a[f'f{i}']=k
        np.savez(c,**a)
    z=np.load(c);m=None
    for i in range(len(z.files)//2):
        x=man(z[f'v{i}'],z[f'f{i}'])
        if x is None and d>.2:return ms(no,.15 if d==.5 else .1,src+'') if not c.endswith('_ince.npz') else None
        m=x if m is None else (m if x is None else m+x)
    return m
def insts(no_sel):
    G=[]
    for p in PT:
        if not no_sel(p):continue
        m=ms(p['no'])
        if m is None:print('ag yok',p['no'],p['n']);continue
        for a in p['at']:
            A=np.array(a).reshape(4,4).T[:3].copy();A[:,3]*=1000;G.append((p,m.transform(A)))
    return G
bb=lambda m:(np.array(m.bounding_box()[:3]),np.array(m.bounding_box()[3:]))
def rot(ax,O,d):
    a=np.radians(d);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);r=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K;return np.hstack([r,(O-r@O)[:,None]])
def hit(G,H,M,mn=5):
    out={};HB=[(q,y,*bb(y)) for q,y in H]
    for p,m in G:
        x=m.transform(M);l,h=bb(x)
        for q,y,l2,h2 in HB:
            if q is p or (l>h2).any() or (l2>h).any():continue
            v=(x^y).volume()
            if v>mn:k=p['no']+' '+p['n']+' × '+q['no']+' '+q['n'];out[k]=max(out.get(k,0),round(v))
    return sorted(out.items(),key=lambda t:-t[1])
