import json,sys,numpy as np,time
from solid import *
from OCP.BRepTools import BRepTools
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
import manifold3d as m3,trimesh
PT=json.load(open('work/parts.json'))
def load(no):
    s=TopoDS_Shape();BRepTools.Read_s(s,f'work/raw/{no}.brep',BRep_Builder());return s
def tess(s,d=.15):
    BRepMesh_IncrementalMesh(s,d,False,.25,True);V=[];F=[];n=0;e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face_s(e.Current());L=TopLoc_Location();t=BRep_Tool.Triangulation_s(f,L)
        if t:
            T=L.Transformation();v=np.array([[ (q:=t.Node(i).Transformed(T)).X(),q.Y(),q.Z()] for i in range(1,t.NbNodes()+1)]);k=np.array([t.Triangle(i).Get() for i in range(1,t.NbTriangles()+1)])-1
            if f.Orientation()==TopAbs_REVERSED:k=k[:,::-1]
            V.append(v);F.append(k+n);n+=len(v)
        e.Next()
    return np.vstack(V),np.vstack(F)
def man(v,f):
    
    for d in (4,3,2):
        m=trimesh.Trimesh(v,f,process=False);m.merge_vertices(digits_vertex=d);m.update_faces(m.nondegenerate_faces(height=1e-9))
        if not m.is_watertight:trimesh.repair.fill_holes(m)
        try:
            r=m3.Manifold(m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)))
            if r.volume()>0:return r
        except Exception:pass
    return None
if __name__=='__main__':
    M=[];bad=[]
    for p in PT:
        ms=None
        for s in solids(load(p['no'])):
            v,f=tess(s);x=man(v,f)
            if x is None:bad.append((p['no'],p['n']));continue
            ms=x if ms is None else ms+x
        if ms is None:continue
        for i,a in enumerate(p['at']):
            A=np.array(a).reshape(4,4).T[:3].copy();A[:,3]*=1000;y=ms.transform(A);b=y.bounding_box();M.append((p,i,y,np.array(b[:3]),np.array(b[3:])))
    print('ornek',len(M),'aglanamayan',sorted(set(bad))[:20])
    lo=np.array([m[3] for m in M]);hi=np.array([m[4] for m in M]);res={};np_=0
    for i in range(len(M)):
        j=np.where((lo[i+1:]<hi[i]-.05).all(1)&(hi[i+1:]>lo[i]+.05).all(1))[0]+i+1
        for k in j:
            if M[i][0]is M[k][0]:continue
            np_+=1;v=(M[i][2]^M[k][2]).volume()
            if v>5:
                q=(M[i][0]['no'],M[k][0]['no']);r=res.setdefault(q,[0,0]);r[0]+=1;r[1]=max(r[1],v)
    N={p['no']:p for p in PT};out=[]
    for (a,b),(n,v) in res.items():
        va,vb=[next(m[2] for m in M if m[0]['no']==q).volume() for q in(a,b)];out.append(dict(a=a,b=b,na=N[a]['n'],nb=N[b]['n'],ta=N[a]['t'],tb=N[b]['t'],adet=n,v=round(v,1),oran=round(v/min(va,vb),3)))
    out.sort(key=lambda r:-r['v']);json.dump(out,open('work/clash.json','w'),ensure_ascii=False);print('cift',np_,'cakisma',len(out))
    for r in out[:int(sys.argv[1]) if len(sys.argv)>1 else 90]:print(r['a'],r['na'],'×',r['b'],r['nb'],r['v'],r['oran'])
