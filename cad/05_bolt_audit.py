"""Her civatanin govdesi hangi parcalardan geciyor, ucu nereye tutunuyor?"""
import json,importlib,os
os.environ['SRC']='raw'
fin=importlib.import_module('02_finish')
import numpy as np,manifold3d as m3
from multiprocessing import Pool
PT=fin.PT
if __name__=='__main__':
    with Pool(2,maxtasksperchild=60) as Q:ms=dict(Q.map(fin.meshes,range(len(PT)),chunksize=6))
    M=[];NU=[fin.A34(a)[:,3] for p in PT if (p['key'] or '')[:1]=='n' for a in p['at']]
    for i,p in enumerate(PT):
        if ms[i] is None or (p['key'] or '')[:1]=='b':continue
        x=m3.Manifold(m3.Mesh(ms[i][0].astype(np.float32),ms[i][1].astype(np.uint32)))
        for a in p['at']:
            y=x.transform(fin.A34(a));b=y.bounding_box();M.append((p,y,np.array(b[:3]),np.array(b[3:])))
    for p in PT:
        if (p['key'] or '')[:1]!='b':continue
        d,L=fin.spec(p)
        for ia,a in enumerate(p['at']):
            A=fin.A34(a);o,ax=A[:,3],-A[:,1];T=fin.tip(o,ax,0.0+1.2);c=m3.Manifold.cylinder(L,d*.42,d*.42,16).transform(T);b=c.bounding_box();lo,hi=np.array(b[:3]),np.array(b[3:]);h=[]
            for q,y,l2,h2 in M:
                if (l2>hi).any() or (h2<lo).any():continue
                v=y^c
                if v.volume()<2:continue
                w=np.array(v.to_mesh().vert_properties)[:,:3];t=(w-o)@ax;h.append((round(t.min(),1),round(t.max(),1),q))
            h.sort(key=lambda x:x[0]);nut=any(np.linalg.norm(np.cross(q-o,ax))<1.5 and 2<(q-o)@ax<L+1 for q in NU);last=max(h,key=lambda x:x[1]) if h else None
            eng=last[1]-last[0] if last else 0;ok=nut or (len(h)>1 and eng>=.9*d) or(len(h)==1 and eng>=.9*d and h[0][0]>1)
            if not ok:print(p['no'],ia,p['n'],p['s'],'|',' ; '.join(f"{x[2]['n']} {x[0]}–{x[1]}" for x in h) or 'HIC')
