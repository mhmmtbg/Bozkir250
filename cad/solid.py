import json,math,sys,time
import numpy as np
from OCP.gp import *
from OCP.BRepBuilderAPI import *
from OCP.BRepPrimAPI import *
from OCP.BRepAlgoAPI import *
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections,BRepOffsetAPI_MakePipeShell,BRepOffsetAPI_MakePipe
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.TopoDS import TopoDS,TopoDS_Shape,TopoDS_Compound
from OCP.TopTools import TopTools_ListOfShape
from OCP.BRep import BRep_Builder,BRep_Tool
from OCP.GC import GC_MakeArcOfCircle
from OCP.ShapeFix import ShapeFix_Solid,ShapeFix_Shape
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepLib import BRepLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import *
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
MM=1000.
P=lambda q:gp_Pnt(float(q[0]),float(q[1]),float(q[2]))
def vol(s):
    g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g);return g.Mass()
def bbox(s):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False);return np.array(b.Get()).reshape(2,3)
def valid(s):return BRepCheck_Analyzer(s).IsValid()
def solids(s):
    e=TopExp_Explorer(s,TopAbs_SOLID);o=[]
    while e.More():o.append(e.Current());e.Next()
    return o
def edge(a,b):return BRepBuilderAPI_MakeEdge(P(a),P(b)).Edge()
def spline(pts,closed=False):
    h=TColgp_HArray1OfPnt(1,len(pts))
    for i,q in enumerate(pts):h.SetValue(i+1,P(q))
    g=GeomAPI_Interpolate(h,closed,1e-6);g.Perform();return BRepBuilderAPI_MakeEdge(g.Curve()).Edge()
def wire(es):
    w=BRepBuilderAPI_MakeWire()
    for e in es:w.Add(e)
    if not w.IsDone():raise ValueError('wire')
    return w.Wire()
def clean(p,eps=1e-4):
    o=[]
    for q in p:
        if not o or np.linalg.norm(np.array(q)-o[-1])>eps:o.append(np.array(q,float))
    if len(o)>1 and np.linalg.norm(o[0]-o[-1])<eps:o.pop()
    return o
def corners(p,lim=33):
    n=len(p);c=[]
    for i in range(n):
        a=p[i]-p[i-1];b=p[(i+1)%n]-p[i];x=a@b/np.linalg.norm(a)/np.linalg.norm(b)
        c.append(math.degrees(math.acos(max(-1,min(1,x))))>lim)
    return c
def poly_edges(p,cs=None):
    """koseler arasi yumusak noktalari egri yapar"""
    n=len(p);cs=corners(p) if cs is None else cs
    if n<7 or sum(cs)==n:return [edge(p[i],p[(i+1)%n]) for i in range(n)]
    # uzun duz kenarlar da kose sayilir
    L=np.array([np.linalg.norm(p[(i+1)%n]-p[i]) for i in range(n)]);med=np.median(L)
    cs=list(cs)
    for i in range(n):
        if L[i]>4*med:cs[i]=True;cs[(i+1)%n]=True
    if not any(cs):return [spline(p,True)]
    k=[i for i in range(n) if cs[i]];o=[]
    for a,b in zip(k,k[1:]+[k[0]+n]):
        q=[p[j%n] for j in range(a,b+1)]
        o.append(edge(q[0],q[1]) if len(q)==2 else spline(q))
    return o
def round_wire(pts,r,z):
    p=clean([[a,b,z] for a,b in pts]);n=len(p);es=[];tan=[]
    for i in range(n):
        a=p[i-1]-p[i];b=p[(i+1)%n]-p[i];la,lb=np.linalg.norm(a),np.linalg.norm(b);k=min(r,la*.45,lb*.45);u,v=a/la,b/lb
        A,B=p[i]+u*k,p[i]+v*k;bi=u+v;lbi=np.linalg.norm(bi)
        if lbi<1e-3 or k<.05:tan.append((A,None,B));continue
        half=math.acos(max(-1,min(1,float(u@v))))/2;R=k*math.tan(half);c=p[i]+bi/lbi*(k/math.cos(half));tan.append((A,c-bi/lbi*R,B))
    for i in range(n):
        A,m,B=tan[i]
        es.append(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(P(A),P(m),P(B)).Value()).Edge() if m is not None else edge(A,B))
        nx=tan[(i+1)%n][0]
        if np.linalg.norm(nx-B)>1e-4:es.append(edge(B,nx))
    return wire(es)
def circle_wire(x,y,r,z):return wire([BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r)).Edge()])
def out_wire(pts,rt,z,cc=None):
    if cc:return circle_wire(*cc,z)
    if rt:return round_wire([[a*MM,b*MM] for a,b in rt['pts']],rt['r']*MM,z)
    p=clean([[a*MM,b*MM,z] for a,b in pts])
    if len(p)>=16:
        c=np.mean(p,0);R=[np.linalg.norm(q-c) for q in p]
        if max(R)-min(R)<1e-3:return circle_wire(c[0],c[1],R[0],z)
    return wire(poly_edges(p))
def prism(w,h):
    f=BRepBuilderAPI_MakeFace(w,True);return BRepPrimAPI_MakePrism(f.Face(),gp_Vec(0,0,h)).Shape()
def ext(o,notes):
    z0,z1=sorted((o['z0']*MM,o['z1']*MM));h=z1-z0
    s=prism(out_wire(o['pts'],o.get('rt'),z0),h);bev=o['bev']*MM
    if bev>=.7:
        try:
            m=BRepFilletAPI_MakeChamfer(s);n=0;e=TopExp_Explorer(s,TopAbs_EDGE);seen=set()
            while e.More():
                E=TopoDS.Edge_s(e.Current());b=bbox(E)
                if b[1,2]-b[0,2]<.01 and E.HashCode(2**31-1) not in seen if hasattr(E,'HashCode') else b[1,2]-b[0,2]<.01:
                    try:m.Add(min(bev,h*.3),E);n+=1
                    except Exception:pass
                e.Next()
            m.Build();c=m.Shape()
            if m.IsDone() and valid(c) and .8*vol(s)<vol(c)<vol(s)*1.0001:s=c;notes['pah']=round(min(bev,h*.3),1)
        except Exception:pass
    for q in o['holes']:
        if 'c' in q and q['c']:w=circle_wire(q['c'][0]*MM,q['c'][1]*MM,q['c'][2]*MM,z0-1)
        else:w=out_wire(q['pts'],q.get('rt'),z0-1)
        s=BRepAlgoAPI_Cut(s,prism(w,h+2)).Shape()
    return s
def frame_from(d):
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.array([1.,0,0]) if abs(d[0])<.9 else np.array([0,1.,0]);x-=d*(x@d);x/=np.linalg.norm(x);return d,x
def rev(o,notes):
    p=np.array(o['p'])*MM;d,x=frame_from(o['dir']);pr=clean([[a*MM,b*MM] for a,b in o['prof']],1e-5)
    closed=len(o['prof'])>2 and np.linalg.norm((np.array(o['prof'][0])-np.array(o['prof'][-1])))<1e-9
    if not closed:
        if pr[0][0]>1e-6:pr=[np.array([0,pr[0][1]])]+pr
        if pr[-1][0]>1e-6:pr=pr+[np.array([0,pr[-1][1]])]
    pts=[p+x*a+d*b for a,b in pr];n=len(pts);w=wire([edge(pts[i],pts[(i+1)%n]) for i in range(n)])
    f=BRepBuilderAPI_MakeFace(w,True).Face();s=BRepPrimAPI_MakeRevol(f,gp_Ax1(P(p),gp_Dir(*d))).Shape()
    if vol(s)<0:s.Reverse()
    if o['seg']<=6:
        R=max(a for a,b in pr);n=o['seg'];y=np.cross(d,x);h0=min(b for a,b in pr)-1;h1=max(b for a,b in pr)+1
        q=[p+d*h0+(x*math.cos(i/n*2*math.pi)+y*math.sin(i/n*2*math.pi))*R for i in range(n)]
        f=BRepBuilderAPI_MakeFace(wire([edge(q[i],q[(i+1)%n]) for i in range(n)]),True).Face()
        s=BRepAlgoAPI_Common(s,BRepPrimAPI_MakePrism(f,gp_Vec(*(d*(h1-h0)))).Shape()).Shape()
    return s
def sweep(pts,r,smooth):
    q=clean([np.array(a)*MM for a in pts],1e-3)
    path=wire([edge(q[0],q[1])]) if len(q)==2 else wire([spline(q)])
    t,x=frame_from(q[1]-q[0]) if len(q)==2 else frame_from(tangent0(path));
    c=wire([BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(P(q[0]),gp_Dir(*t)),r)).Edge()])
    m=BRepOffsetAPI_MakePipeShell(path);m.SetMode(False);m.Add(c);m.Build();m.MakeSolid();s=m.Shape()
    if vol(s)<0:s.Reverse()
    return s
def tangent0(w):
    from OCP.BRepAdaptor import BRepAdaptor_CompCurve
    a=BRepAdaptor_CompCurve(w);p=gp_Pnt();v=gp_Vec();a.D1(a.FirstParameter(),p,v);return np.array([v.X(),v.Y(),v.Z()])
def tube(o,notes,w):
    r=o['r']
    if isinstance(r,list):
        if max(r)-min(r)<1e-6:r=r[0]
        else:
            pts=[np.array(a)*MM for a in o['pts']];ts=BRepOffsetAPI_ThruSections(True,False,1e-4)
            for i,q in enumerate(pts):
                t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t);ts.AddWire(wire([BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(P(q),gp_Dir(*t)),r[i]*MM)).Edge()]))
            ts.CheckCompatibility(False);ts.Build();s=ts.Shape()
            if vol(s)<0:s.Reverse()
            return s
    pts=o['pts'];
    if o['smooth'] and len(pts)>16:
        k=max(1,len(pts)//14);pts=pts[:-1:k]+[pts[-1]]
    if w and w*MM<r*MM*.8:
        try:
            q=clean([np.array(a)*MM for a in pts],1e-3);path=wire([edge(q[0],q[1])] if len(q)==2 else [spline(q)]);t,x=frame_from(q[1]-q[0]) if len(q)==2 else frame_from(tangent0(path))
            cw=lambda R:wire([BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(P(q[0]),gp_Dir(*t)),R)).Edge()]);f=BRepBuilderAPI_MakeFace(gp_Pln(P(q[0]),gp_Dir(*t)),cw(r*MM));f.Add(TopoDS.Wire_s(cw((r-w)*MM).Reversed()))
            m=BRepOffsetAPI_MakePipe(path,f.Face());m.Build();s=m.Shape();L=sum(np.linalg.norm(b-a) for a,b in zip(q,q[1:]));ex=math.pi*((r*MM)**2-((r-w)*MM)**2)*L
            if vol(s)<0:s.Reverse()
            if valid(s) and .93*ex<vol(s)<1.08*ex:notes['boru']=(r*2*MM,w*MM);return s
        except Exception:pass
    s=None
    for alt in (pts,o['pts'],o['pts'][:-1:2]+[o['pts'][-1]],o['pts'][:-1:4]+[o['pts'][-1]],o['pts'][:-1:5]+[o['pts'][-1]]):
        try:
            s=sweep(alt,r*MM,o['smooth']);L=sum(math.dist(a,b) for a,b in zip(alt,alt[1:]))*MM
            if valid(s) and .9<vol(s)/(math.pi*(r*MM)**2*L)<1.1:pts=alt;break
            s=None
        except Exception:s=None
    if s is None:s=sweep(pts,r*MM,False)
    if w and w*MM<r*MM*.8:
        i=sweep(pts,(r-w)*MM,o['smooth']);c=BRepAlgoAPI_Cut(s,i).Shape()
        if valid(c) and vol(c)>0:notes['boru']=(r*2*MM,w*MM);return c
    return s
def sect(sec,cs):
    return wire(poly_edges(sec,cs))
def loft_solid(S):
    n=len(S[0]);m=[any(x) for x in zip(*[corners(s) for s in S])]
    for ruled in ([True] if len(S)<=4 else [False,True]):
        try:
            t=BRepOffsetAPI_ThruSections(True,ruled,1e-3)
            for s in S:
                es=fixed_edges(s,m);t.AddWire(wire(es))
            t.CheckCompatibility(False);t.Build();s=t.Shape();v=vol(s)
            if v<0:s.Reverse()
            if valid(s) and abs(v)>1:return s
        except Exception as e:err=e
    raise ValueError('loft')
def fixed_edges(p,cs):
    n=len(p)
    if not any(cs):return [spline(p,True)]
    k=[i for i in range(n) if cs[i]];o=[]
    for a,b in zip(k,k[1:]+[k[0]+n]):
        q=[p[j%n] for j in range(a,b+1)];o.append(edge(q[0],q[1]) if len(q)==2 else spline(q))
    return o
def inset_sections(S,w):
    C=[np.mean(s,0) for s in S];out=[]
    for i,s in enumerate(S):
        n=len(s);a=np.array(s);nm=np.zeros(3)
        for k in range(n):nm+=np.cross(a[k]-C[i],a[(k+1)%n]-C[i])
        nm/=np.linalg.norm(nm);r=[]
        for k in range(n):
            e1=a[k]-a[k-1];e2=a[(k+1)%n]-a[k];d=np.cross(nm,e1/np.linalg.norm(e1))+np.cross(nm,e2/np.linalg.norm(e2));l=np.linalg.norm(d)
            r.append(a[k]+d/l*w*min(1.3,2/l) if l>1e-6 else a[k])
        out.append(r)
    d0=C[1]-C[0];d1=C[-2]-C[-1];out[0]=[p+d0/np.linalg.norm(d0)*w for p in out[0]];out[-1]=[p+d1/np.linalg.norm(d1)*w for p in out[-1]];return out
def loft(o,notes,w=0):
    S=[[np.array(q)*MM for q in s] for s in o['secs']]
    if not o['caps']:
        k=(len(S)-1)//2;a,b=loft_solid(S[:k]),loft_solid(S[k:2*k]);return BRepAlgoAPI_Cut(a,b).Shape()
    if len(S)>2 and np.linalg.norm(np.ptp(np.array(S[-1]),0))<1:S=S[:-1]
    s=loft_solid(S)
    if w:
        try:
            i=loft_solid(inset_sections(S,w*MM));c=BRepAlgoAPI_Cut(s,i).Shape()
            if valid(c) and vol(c)<vol(s)*.95 and vol(i)<vol(s):notes['kabuk']=w*MM;return c
        except Exception:pass
        for q in(1,.8): # yedek: kesitleri merkeze gore kucult
            try:
                I=[]
                for z in inset_sections(S,w*MM)[:1]+S[1:-1]+inset_sections(S,w*MM)[-1:]:
                    a=np.array(z);c=(a.max(0)+a.min(0))/2;h=(a.max(0)-a.min(0))/2;f=np.where(h>w*MM*2,(h-w*MM/q)/np.maximum(h,1e-9),1);I.append([c+(p-c)*f for p in a])
                i=loft_solid(I);c=BRepAlgoAPI_Cut(s,i).Shape()
                if valid(c) and vol(c)<vol(s)*.9:notes['kabuk']=w*MM;return c
            except Exception:pass
        notes['dolu']=1
    return s
def prim(o,notes):
    t,p=o['type'],o['par']
    if t=='BoxGeometry':return BRepPrimAPI_MakeBox(gp_Pnt(-p['width']*500,-p['height']*500,-p['depth']*500),p['width']*MM,p['height']*MM,p['depth']*MM).Shape()
    if t=='TorusGeometry':return BRepPrimAPI_MakeTorus(p['radius']*MM,p['tube']*MM).Shape()
    if t=='IcosahedronGeometry':return BRepPrimAPI_MakeSphere(p['radius']*MM).Shape()
    if t in('ConeGeometry','CylinderGeometry'):
        r1=p.get('radiusBottom',p.get('radius'))*MM;r2=p.get('radiusTop',0)*MM;h=p['height']*MM;ax=gp_Ax2(gp_Pnt(0,-h/2,0),gp_Dir(0,1,0))
        return BRepPrimAPI_MakeCylinder(ax,r1,h).Shape() if abs(r1-r2)<1e-6 else BRepPrimAPI_MakeCone(ax,r1,r2,h).Shape()
    raise ValueError(t)
def trsf(s,e):
    m=np.array(e,float).reshape(4,4).T;m[:3,3]*=MM
    if np.allclose(m,np.eye(4)):return s
    A=m[:3,:3];sc=abs(np.linalg.det(A))**(1/3)
    if np.allclose(A@A.T,np.eye(3)*sc*sc,atol=1e-6):
        t=gp_Trsf();d=np.linalg.det(A)
        if d>0:t.SetValues(*m[:3,:4].ravel());return BRepBuilderAPI_Transform(s,t,True).Shape()
        F=np.diag([1,1,-1.]);t1=gp_Trsf();t1.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,0,1)));t.SetValues(*np.hstack([A@F,m[:3,3:]]).ravel())
        return BRepBuilderAPI_Transform(BRepBuilderAPI_Transform(s,t1,True).Shape(),t,True).Shape()
    g=gp_GTrsf()
    for i in range(3):
        for j in range(4):g.SetValue(i+1,j+1,m[i,j])
    return BRepBuilderAPI_GTransform(s,g,True).Shape()
def compound(ss):
    c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
    for s in ss:b.Add(c,s)
    return c
def fuse1(A,B,fz=1e-3):
    a,b=TopTools_ListOfShape(),TopTools_ListOfShape();a.Append(A);[b.Append(x) for x in B];f=BRepAlgoAPI_Fuse();f.SetArguments(a);f.SetTools(b);f.SetFuzzyValue(fz);f.Build();return f.Shape()
def fuse(ss):
    if len(ss)==1:return ss[0]
    ss=sorted(ss,key=lambda s:-abs(vol(s)))
    if len(ss)>30:return fuse1(ss[0],ss[1:])
    r=ss[0]
    for s in ss[1:]: # tek tek: toplu birlestirme karterde hacim kaybediyordu
        v=vol(r)
        for fz in(1e-3,1e-2):
            q=fuse1(r,[s],fz)
            if valid(q) and v*.9995<=vol(q)<=v+abs(vol(s))*1.001:r=q;break
        else:r=compound([r,s])
    return r
def build(p):
    notes={};ss=[]
    for o in p['g']:
        k=o['op'];s={'ext':lambda:ext(o,notes),'rev':lambda:rev(o,notes),'tube':lambda:tube(o,notes,p['w']),'loft':lambda:loft(o,notes,p['w']),'prim':lambda:prim(o,notes)}[k]()
        ss.append(trsf(s,o['M']))
    if len(ss)>60:return compound(ss),{**notes,'birlesik':1}
    if len(ss)==1:r=ss[0]
    else:
        r=fuse(ss);vs=sum(abs(vol(s)) for s in ss)
        if not(valid(r) and max(abs(vol(s)) for s in ss)*.99<vol(r)<vs*1.01):r=compound(ss);notes['birlesik']=1
        else:
            try:
                u=ShapeUpgrade_UnifySameDomain(r,True,True,False);u.Build();q=u.Shape()
                if valid(q) and abs(vol(q)-vol(r))<1e-3*vol(r):r=q
            except Exception:pass
    for o in p.get('c',[]):
        t=trsf({'rev':rev,'ext':ext}[o['op']](o,{}),o['M']);q=BRepAlgoAPI_Cut(r,t).Shape()
        if valid(q):r=q
    # Et kalinligi tek dolu govdeye verilmisse not
    notes['govde']=len(solids(r));notes['gecerli']=bool(valid(r));return r,notes
