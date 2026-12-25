import json,time,os,sys,traceback
from solid import *
from OCP.BRepTools import BRepTools
from multiprocessing import Pool
PT=json.load(open('work/parts.json'));os.makedirs('work/raw',exist_ok=True)
def temiz(no,s):
    if no!='701-01':return s
    for z in(86.,-126.):
        c=BRepAlgoAPI_Cut(s,BRepPrimAPI_MakeCylinder(gp_Ax2(P(np.array([-170,400,z])),gp_Dir(0,0,1)),20.,40.).Shape()).Shape()
        if valid(c):s=c
        else:print('salincak yuva olmadi')
    return max(solids(s),key=vol)
def bogaz(p):
    """Sasi borusu: direksiyon bogazina (O60) agizlanmis duz giris + bukulmus boru"""
    sn,cs=math.sin(.48),math.cos(.48);pf=np.array([cs,sn,0]);ax=np.array([-sn,cs,0]);o=np.array([720,347,0])-65*pf+595*ax
    g=p['g'][0];r=g['r'];r=(r[0] if isinstance(r,list) else r)*1000;w=p['w']*1000;Q=[np.array(a)*1000 for a in g['pts']];ds=[np.linalg.norm(np.cross(q-o,ax)) for q in Q]
    m=next(i for i in range(1,len(Q)) if ds[i]>30+r+4);rest=g['pts'][m:]
    k=max(1,len(rest)//14) if g['smooth'] and len(rest)>16 else 1;pp=rest if k==1 else rest[:-1:k]+[rest[-1]]
    d=tangent0(wire([spline(clean([np.array(x)*MM for x in pp],1e-3))]));d=np.array([d[0],d[1],d[2]]) if not hasattr(d,'X') else np.array([d.X(),d.Y(),d.Z()]);d=d/np.linalg.norm(d);L=float(np.linalg.norm(Q[m]-Q[0]));a=Q[m]-d*L
    big=lambda s:max(solids(s),key=vol);C=BRepPrimAPI_MakeCylinder(gp_Ax2(P(o),gp_Dir(*ax)),30.,140.).Shape()
    c=lambda R:big(BRepAlgoAPI_Cut(BRepPrimAPI_MakeCylinder(gp_Ax2(P(a),gp_Dir(*d)),R,L).Shape(),C).Shape());st=BRepAlgoAPI_Cut(c(r),c(r-w)).Shape()
    n={};e=tube({**g,'pts':g['pts'][m:],'ctrl':[]},n,p['w']);s=next((q for q in(fuse1(e,[st],f) for f in(1e-3,.02,.05,.1,.2)) if len(solids(q))==1 and valid(q)),compound([e,st]));v=vol(e)+vol(st);n.update(govde=len(solids(s)),gecerli=bool(valid(s)))
    if n['govde']!=1 or not .97*v<vol(s)<1.01*v:print('agizlama',p['no'],n,vol(s)/v)
    return trsf(s,g['M']),n
def f(i):
    p=PT[i];t=time.time()
    try:
        s,n=bogaz(p) if p['no'] in('101-02','101-03','101-04','101-05','101-06','101-07') else build(p);s=temiz(p['no'],s);BRepTools.Write_s(s,f'work/raw/{p["no"]}.brep');b=bbox(s);return dict(no=p['no'],n=p['n'],t=p['t'],vol=vol(s),bb=(b[1]-b[0]).round(2).tolist(),notes=n,dt=round(time.time()-t,1))
    except Exception as e:return dict(no=p['no'],n=p['n'],t=p['t'],err=repr(e)[:120],tb=traceback.format_exc()[-300:])
if __name__=='__main__':
    with Pool(2,maxtasksperchild=40) as P:R=P.map(f,[i for i,p in enumerate(PT) if len(sys.argv)<2 or p['no'] in sys.argv[1:]],chunksize=4)
    if len(sys.argv)>1:
        O={r['no']:r for r in json.load(open('work/solids.json'))};O.update({r['no']:r for r in R});R=[O[p['no']] for p in PT]
    json.dump(R,open('work/solids.json','w'));bad=[r for r in R if 'err' in r]
    print('tamam',len(R)-len(bad),'hata',len(bad));[print(r['no'],r['n'],r['err'],r['tb'][-160:].replace('\n',' ')) for r in bad[:25]]
    print('gecersiz/coklu',[(r['no'],r['n'],r['notes'].get('govde'),r['notes'].get('gecerli')) for r in R if 'err' not in r and r['t']=='İmalat' and (r['notes'].get('birlesik') or r['notes'].get('govde')!=1 or not r['notes'].get('gecerli'))])
    m={p['no']:p for p in PT};d=[]
    for r in R:
        if 'err' in r:continue
        p=m[r['no']]
        if p['kgo'] is None and not p['w']:
            k=r['vol']*1e-9*p['rho'];
            if abs(k-p['kg'])>.12*p['kg']:d.append((r['no'],r['n'],round(p['kg'],3),round(k,3)))
    print('kutle farki',len(d),d[:40]);print('yavas',sorted([(r.get('dt',0),r['n']) for r in R])[-6:])
