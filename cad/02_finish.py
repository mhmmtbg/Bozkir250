"""Ham govdelere delik, yatak yuvasi ve gecis bosluklarini isler; ozellik listesini yazar."""
import json,os,sys,re,time
import numpy as np
from solid import *
from solid import tube as mktube
from clash import tess,man
from OCP.BRepTools import BRepTools
from multiprocessing import Pool
import manifold3d as m3
W='work/';PT=json.load(open(W+'parts.json'));IX={p['no']:i for i,p in enumerate(PT)};ST=os.environ.get('SRC','raw')
CLR={3.5:4.0,5:5.5,6:6.6,8:9.0,10:11.0,12:13.5,14:15.5,16:17.5,18:20.0,3:3.4};TAP={3:2.5,5:4.2,6:5.0,8:6.8,10:8.5,12:10.2,16:14.0,18:15.5}
SOFT={'PP','ABS','PA','PC','PE','PU','NR','EPDM','NBR','PAP','FKM','ROC','GRA','PTFE'}
def load(no,d=ST):
    s=TopoDS_Shape();BRepTools.Read_s(s,f'{W}{d}/{no}.brep',BRep_Builder());return s
def A34(a):
    A=np.array(a).reshape(4,4).T[:3].copy();A[:,3]*=1000;return A
# (kesilen, kesen): tasarim geregi yuva/agizlama. ':d' donen parca, cevresinde 1 mm bosluk
FORCE={}
for x in '''205-02<202-09:d 204-01<202-14:d 204-01<206-02 205-02<206-02 204-01<203-06 205-02<203-06 211-02<203-06 205-02<212-01 213-08<205-02 213-08<206-02 213-08<208-04 208-09<208-04 207-02<208-04
207-02<207-08 207-02<208-01 207-02<208-02 206-02<206-07 204-01<204-03 204-01<203-09 208-06<208-01 208-06<208-02 205-02<205-01 204-01<205-01 206-02<206-08 206-02<213-07 205-02<213-07 204-01<206-01 205-02<206-01 213-08<206-01
211-14<211-13:d 211-05<209-05:d 211-05<704-13 701-07<701-01 701-08<701-01 704-07<701-01 205-02<701-01 104-01<103-01 104-01<103-02 103-01<101-04 103-02<101-05 103-04<101-07 105-01<101-04 105-02<101-05 106-02<106-03
101-15<102-01 101-15<102-02 102-03<101-17 102-04<101-18 102-03<101-22 102-01<101-17 102-02<101-18 102-03<101-02 102-04<101-03 105-08<102-03 105-09<102-04 302-10<105-08 603-02<603-01 603-03<603-01 604-07<604-01 704-07<704-01
301-02<301-04 603-29<603-01 603-30<603-01 604-18<604-14 501-07<101-06 501-08<101-07 902-09<501-03 902-10<501-04 902-09<501-07 902-10<501-08 602-07<603-02 704-18<704-17 1004-23<603-03'''.split():
    a,b=x.split('<');b,_,m=b.partition(':');FORCE[a,b]='don' if m else 'ex'
def rank(p):
    if p['no'] in('206-05','206-06'):return 2
    k=(p['key'] or '')[:1]
    if k in('b','n'):return 0
    if k in('r','s','c') or p['t']=='Standart':return 1
    if p['m']=='PU' or p['no']=='401-01':return 9
    if p['t']=='İmalat' and all(o['op']=='rev' for o in p['g']) and len(p['g'])<=2 and p['m'] not in SOFT and p['m']!='ALD':return 2
    if p['t']=='Satın alma':return 3
    return 7 if p['m'] in SOFT else 5
def pieces(p):
    """B-rep ag vermezse ilkel govdelerin agini birlestir"""
    from solid import ext as E_,rev as R_,loft as L_,prim as P_
    fn={'ext':lambda o:E_(o,{}),'rev':lambda o:R_(o,{}),'loft':lambda o:L_(o,{},p['w']),'prim':lambda o:P_(o,{}),'tube':lambda o:mktube(o,{},p['w'])};R=None
    def one(o):
        s=trsf(fn[o['op']](o),o['M'])
        for d in(.3,.1,.6):
            x=man(*tess(s,d))
            if x is not None:return x
    for o in p['g']:
        x=one(o)
        if x is None:print('parca agi yok',p['n'],o['op']);continue
        R=x if R is None else R+x
    for o in p.get('c',[]):
        x=one(o)
        if x is not None:R=R-x
    return R
def meshes(i):
    p=PT[i];r=None
    try:
        for s in solids(load(p['no'])):
            for d in(.3,.12,.6,.05,1.2):
                BRepTools.Clean_s(s);x=man(*tess(s,d))
                if x is not None and abs(x.volume()/max(vol(s),1e-6)-1)<.05:break
                x=None
            if x is None:print('ag sorunu',p['no'],p['n'],round(vol(s)),flush=True)
            if x is not None:r=x if r is None else r+x
        if ST=='raw' and abs((r.volume() if r else 0)/sum(vol(q) for q in solids(load(p['no'])))-1)>.05:r=pieces(p) or r
        if r is None:return i,None
        m=r.to_mesh();return i,(np.array(m.vert_properties)[:,:3],np.array(m.tri_verts))
    except Exception as e:return i,None
def tr(s,M):
    t=gp_Trsf();t.SetValues(*M.ravel());return BRepBuilderAPI_Transform(s,t,True).Shape()
def cylinder(p,d,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(P(p),gp_Dir(*[float(x) for x in d])),float(r),float(h)).Shape()
def inv(M):
    R=M[:,:3].T;return np.hstack([R,(-R@M[:,3])[:,None]])
def mul(A,B):return np.hstack([A[:,:3]@B[:,:3],(A[:,:3]@B[:,3]+A[:,3])[:,None]])
def spec(p):
    m=re.search(r'b?M([\d.]+)×(\d+)',p['key'] or p['s']);return float(m[1]),float(m[2])
def work(a):
    i,gs=a;h=PT[i];s=load(h['no']);v0=vol(s);feat=[];log=[];Hi=inv(A34(h['at'][0]));skin=h['w']*1000
    for qi,(g,j,v,mode) in enumerate(gs):
        open(f'{W}prog/{i}','w').write(str(qi))
        p=PT[g];M=mul(Hi,A34(p['at'][j]));k=(p['key'] or '')[:1];q=None
        try:
            if k=='b':
                d,L=spec(p);o=M[:,3];ax=-M[:,1]
                if mode=='tap':q=[cylinder(o,ax,TAP[d]/2,L+max(2,.4*d))];feat.append(dict(t='tap',d=d,p=o.tolist(),a=ax.tolist(),L=L))
                else:q=[cylinder(o-ax*.01,ax,CLR[d]/2,L+1)];feat.append(dict(t='hole',d=CLR[d],m=d,p=o.tolist(),a=ax.tolist()))
                if mode=='cb' or mode=='tapcb':q.append(cylinder(o,-ax,1.15*d+.3,d*1.1+30 if False else d*1.1));feat.append(dict(t='cb',d=2.3*d+.6,p=o.tolist(),a=ax.tolist()))
            elif k=='n':
                d=float(re.match(r'n([\d.]+)',p['key'])[1]);o=M[:,3];ax=M[:,1];q=[cylinder(o,ax,1.15*d+.3,d*.95)]
            elif mode=='don':
                vv=tess(load(p['no']),.5)[0];vv=vv@M[:,:3].T+M[:,3];c=(vv.min(0)+vv.max(0))/2;r_=np.hypot(vv[:,0]-c[0],vv[:,1]-c[1]).max()+1;q=[cylinder([c[0],c[1],vv[:,2].min()-.7],[0,0,1],r_,np.ptp(vv[:,2])+1.4)]
            elif mode in('tube','dolu'):
                n={};q=[]
                for o in p['g']:
                    if o['op']!='tube':continue
                    c=0 if mode=='dolu' else (5 if h['no']=='401-01' else 1.5)/1000;oo={**o,'r':[x+c for x in o['r']] if isinstance(o['r'],list) else o['r']+c}
                    q.append(tr(trsf(mktube(oo,n,0),o['M']),M))
            else:
                q=[tr(load(p['no']),M)]
                if k in('r','s') or rank(p)<=2:
                    feat.append(dict(t='fit',g=p['no'],n=p['n'],s=p['s'],k=k,p=M[:,3].tolist()))
            r=s
            for t in q:
                c=BRepAlgoAPI_Cut(r,t).Shape()
                if not valid(c):
                    f=ShapeFix_Shape(c);f.Perform();c=f.Shape()
                if valid(c) and vol(c)>v0*.3:r=c
                else:log.append((p['no'],p['n'],'kesilemedi'))
            s=r
        except Exception as e:log.append((p['no'],p['n'],repr(e)[:60]))
    B=solids(s);
    if len(B)>1:
        vs=[vol(b) for b in B];mx=max(vs);keep=[b for b,x in zip(B,vs) if x>(.3 if h['no'] in('103-01','103-02','701-10','905-03') else .04)*mx]
        if len(keep)<len(B):s=keep[0] if len(keep)==1 else compound(keep)
    BRepTools.Write_s(s,f'{W}cad/{h["no"]}.brep');return i,feat,log,len(solids(s)),vol(s)/v0
def child(a,q):q.put(work(a))
def guarded(a):
    """her parca ayri surecte; takilan kesim atlanir"""
    import multiprocessing as mp
    i,gs=a;gs=list(gs);skip=[]
    while True:
        q=mp.get_context('fork').Queue();p=mp.get_context('fork').Process(target=child,args=((i,gs),q));p.start();lim=60+12*len(gs)
        try:r=q.get(timeout=min(lim,100));p.join();return (*r[:2],r[2]+skip,*r[3:])
        except Exception:
            p.kill();p.join();k=int(open(f'{W}prog/{i}').read()) if os.path.exists(f'{W}prog/{i}') else 0
            if not gs:
                import shutil;shutil.copy(f'{W}{ST}/{PT[i]["no"]}.brep',f'{W}cad/{PT[i]["no"]}.brep');return i,[],skip+['ham birakildi'],1,1.
            g=gs.pop(min(k,len(gs)-1));skip.append((PT[g[0]]['no'],PT[g[0]]['n'],'takildi'))
def clashes(ms):
    M=[]
    for i,p in enumerate(PT):
        if ms[i] is None:continue
        x=m3.Manifold(m3.Mesh(ms[i][0].astype(np.float32),ms[i][1].astype(np.uint32)))
        for j,a in enumerate(p['at']):
            y=x.transform(A34(a));b=y.bounding_box();M.append((i,j,y,np.array(b[:3]),np.array(b[3:]),x.volume()))
    lo=np.array([m[3] for m in M]);hi=np.array([m[4] for m in M]);R=[]
    for a in range(len(M)):
        k=np.where((lo[a+1:]<hi[a]-.02).all(1)&(hi[a+1:]>lo[a]+.02).all(1))[0]+a+1
        for b in k:
            if M[a][0]==M[b][0]:continue
            if M[a][1]>0 and M[b][1]>0 and PT[M[a][0]]['key'] is None and PT[M[b][0]]['key'] is None and (M[a][1]!=M[b][1]):continue
            v=(M[a][2]^M[b][2]).volume()
            if v>3:R.append((M[a][0],M[a][1],M[b][0],M[b][1],float(v),float(min(M[a][5],M[b][5]))))
    return R
WELD={'101','102','701w'}
def artimli(J):
    # is listesi ve ham katilari degismeyen parcalarin onceki sonucunu geri al
    import shutil
    if not os.path.exists(W+'jobs_eski.json') or not os.path.isdir(W+'feat_eski'):return
    O=json.load(open(W+'jobs_eski.json'));os.makedirs(W+'feat',exist_ok=True);n=0;mt=lambda f:os.path.getmtime(f) if os.path.exists(f) else 0
    for i,p in enumerate(PT):
        f=f"{W}feat_eski/{p['no']}.json";c=mt(f"{W}cad/{p['no']}.brep")
        if p['t']!='İmalat' or not os.path.exists(f):continue
        k=lambda L:sorted((q[0],q[1],q[3]) for q in L)
        if k(J[i])!=k(O.get(str(i),[])) or mt(f"{W}raw/{p['no']}.brep")>c or any(mt(f"{W}raw/{PT[q[0]]['no']}.brep")>c for q in J[i]):continue
        shutil.copy(f,W+'feat/');n+=1
    print('degismeyen',n)
def main():
    os.makedirs(W+'cad',exist_ok=True);t=time.time()
    if 'devam' in sys.argv:return cut(json.load(open(W+'jobs.json')),t)
    import shutil;os.path.isdir(W+'feat') and shutil.rmtree(W+'feat_eski',ignore_errors=True);shutil.copy(W+'jobs.json',W+'jobs_eski.json') if os.path.exists(W+'jobs.json') and os.path.isdir(W+'feat') else None;shutil.move(W+'feat',W+'feat_eski') if os.path.isdir(W+'feat') else None
    with Pool(2,maxtasksperchild=60) as Q:ms=dict(Q.map(meshes,range(len(PT)),chunksize=6))
    print('ag yok',[PT[i]['n'] for i in ms if ms[i] is None],round(time.time()-t));R=clashes(ms);print('ham cakisma ornegi',len(R),round(time.time()-t))
    RES=[];J={i:[] for i in range(len(PT))};shank={}
    for a,ja,b,jb,v,mn in R:
        pa,pb=PT[a],PT[b];ra,rb=rank(pa),rank(pb)
        if pa['no'][:3]==pb['no'][:3] and pa['no'][:3] in WELD and (pa['no'],pb['no']) not in FORCE and (pb['no'],pa['no']) not in FORCE:continue
        fo=FORCE.get((pa['no'],pb['no'])) or FORCE.get((pb['no'],pa['no']))
        if fo:
            h,jh,g,jg=(a,ja,b,jb) if (pa['no'],pb['no']) in FORCE else (b,jb,a,ja)
            if fo=='ex' and PT[g]['w'] and PT[g]['g'][0]['op']=='tube':fo='dolu'
            if jh==0:J[h].append([g,jg,v,fo])
            continue
        va,vb=[np.ptp(ms[q][0],0).prod() for q in(a,b)]
        if ra>rb or (ra==rb and va>=vb):h,jh,g,jg=a,ja,b,jb
        else:h,jh,g,jg=b,jb,a,ja
        if PT[h]['t']!='İmalat' or jh!=0:
            if PT[h]['t']=='İmalat' and jh!=0:continue
            continue
        k=(PT[g]['key'] or '')[:1];mode='ex'
        if k=='b':shank.setdefault((g,jg),[]).append(h)
        elif k!='n' and PT[g]['g'] and all(o['op']=='tube' for o in PT[g]['g']) and not PT[g]['key']:mode='tube'
        soft=rank(PT[h])>=7
        if not soft and PT[g]['m'] in('EPDM','NR','PU') and k not in('r','s'):continue
        if not soft and k not in('b','n','r','s','c') and not(rank(PT[g])<=2 or all(o['op']=='rev' for o in PT[g]['g'])):RES.append([h,g,round(v)]);continue
        J[h].append([g,jg,v,mode])
    # civata: uca en yakin ana parca disli, digerleri gecis
    NUTS=[(A34(a)[:,3]) for p in PT if (p['key'] or '')[:1]=='n' for a in p['at']]
    for (g,j),hs in shank.items():
        M=A34(PT[g]['at'][j]);o,ax=M[:,3],-M[:,1];d,L=spec(PT[g]);dep={}
        nut=any(np.linalg.norm(np.cross(n-o,ax))<1.5 and (n-o)@ax>2 for n in NUTS)
        for h in hs:
            x=m3.Manifold(m3.Mesh(ms[h][0].astype(np.float32),ms[h][1].astype(np.uint32)))
            best=0
            for a in PT[h]['at'][:1]:
                A=A34(a);v=ms[h][0]@A[:,:3].T+A[:,3];w=v-o;t_=w@ax;r=np.linalg.norm(w-np.outer(t_,ax),axis=1);best=float(((x.transform(A))^m3.Manifold.cylinder(1,d*.4,d*.4,16).transform(tip(o,ax,L))).volume())
            dep[h]=best
        last=max(dep,key=dep.get) if dep else None
        for h in hs:
            tap=h==last and not nut and dep[h]>1 and PT[h]['m'] not in SOFT
            for q in J[h]:
                if q[0]==g and q[1]==j:q[3]='tap' if tap else 'hole'
    json.dump(RES,open(W+'residual.json','w'));json.dump(J,open(W+'jobs.json','w'));print('isler hazir',round(time.time()-t));artimli(J)
NOCUT={'603-01'}
def cut(J,t):
    J={int(k):([q for q in v if q[3] in('tap','hole')] if PT[int(k)]['no'] in NOCUT else [q for q in v if not(PT[int(k)]['no'] in('401-01','901-03') and PT[q[0]]['no'][:3] in('901','902','905','903'))]) for k,v in J.items()};os.makedirs(W+'feat',exist_ok=True);os.makedirs(W+'prog',exist_ok=True);lim=float(sys.argv[2]) if len(sys.argv)>2 else 1e9
    T=[(i,sorted(J[i],key=lambda q:(q[3] in('tap','hole'),))) for i in J if PT[i]['t']=='İmalat' and not os.path.exists(f"{W}feat/{PT[i]['no']}.json")]
    from concurrent.futures import ThreadPoolExecutor
    def go(a):
        if time.time()-t>lim:return
        i,feat,log,n,ra=guarded(a);json.dump(dict(feat=feat,log=log,n=n,ra=ra),open(f"{W}feat/{PT[i]['no']}.json",'w'),ensure_ascii=False)
        if log or n>1 or ra<.75:print(PT[i]['no'],PT[i]['n'],'govde',n,'oran',round(ra,2),[tuple(q) if not isinstance(q,str) else q for q in log[:6]],flush=True)
    with ThreadPoolExecutor(2) as Q:list(Q.map(go,T))
    left=sum(not os.path.exists(f"{W}feat/{p['no']}.json") for p in PT if p['t']=='İmalat');print('kalan',left,'sure',round(time.time()-t))
    if left==0:
        import shutil
        for p in PT:
            if p['t']!='İmalat':shutil.copy(f'{W}raw/{p["no"]}.brep',f'{W}cad/{p["no"]}.brep')
        json.dump({p['no']:json.load(open(f"{W}feat/{p['no']}.json"))['feat'] for p in PT if p['t']=='İmalat'},open(W+'features.json','w'),ensure_ascii=False)
def tip(o,ax,L):
    d,x=frame_from(ax);y=np.cross(d,x);return np.column_stack([x,y,d,o+ax*(L-1.2)])
if __name__=='__main__':main()
