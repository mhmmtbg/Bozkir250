"""Dogrusal statik 3B FEA: gmsh (C3D10) + CalculiX. Birimler mm, N, MPa."""
import numpy as np,subprocess,os,json,sys
E_={'A60':(69000,.33),'A75':(71700,.33),'ALD':(74000,.33),'S355':(210000,.3),'C42':(210000,.3),'C16':(210000,.3),'CRM':(205000,.3),'X5':(195000,.3),'TI':(76000,.33),'X30':(210000,.3)}
def run(name,brep,mat,fix,loads,size,wd='work/fea/',pres=()):
    """fix/pres/loads: secici(xyz)->mask; loads: (secici,[Fx,Fy,Fz]); pres: (secici_ucgen(merkez,normal),MPa)"""
    import gmsh
    os.makedirs(wd,exist_ok=True);err=None
    for k_,(f_,alg,heal) in enumerate(((1,1,0),(.8,1,1),(.65,10,1),(1.25,1,1),(.5,1,1))):
        if gmsh.isInitialized():gmsh.finalize()
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
        try:
            gmsh.model.occ.importShapes(brep)
            if heal:gmsh.model.occ.healShapes(tolerance=.02)
            gmsh.model.occ.synchronize();sz=size*f_
            for k,v in(('Mesh.MeshSizeMax',sz),('Mesh.MeshSizeMin',sz*.25),('Mesh.MeshSizeFromCurvature',14),('Mesh.ElementOrder',2),('Mesh.SecondOrderLinear',1),('Mesh.Algorithm3D',alg),('Mesh.Optimize',1)):gmsh.option.setNumber(k,v)
            gmsh.model.mesh.generate(3);t,xyz,_=gmsh.model.mesh.getNodes();xyz=xyz.reshape(-1,3);ix={int(a):i for i,a in enumerate(t)}
            et,_,en=gmsh.model.mesh.getElements(3);T=np.array([ix[int(a)] for a in en[list(et).index(11)]]).reshape(-1,10)
            st,_,sn=gmsh.model.mesh.getElements(2);S=np.array([ix[int(a)] for a in sn[list(st).index(9)]]).reshape(-1,6);gmsh.finalize();break
        except Exception as e:err=e
    else:
        gmsh.finalize();raise err
    used=np.unique(T);re=-np.ones(len(xyz),int);re[used]=np.arange(len(used));xyz=xyz[used];T=re[T];S=re[S];S=S[(S>=0).all(1)]
    a,b,c=xyz[S[:,0]],xyz[S[:,1]],xyz[S[:,2]];nn=np.cross(b-a,c-a)/2;ar=np.linalg.norm(nn,axis=1);cen=(a+b+c)/3;w=np.zeros(len(xyz))
    for k in(3,4,5):np.add.at(w,S[:,k],ar/3)
    np.add.at(w,S[:,0],ar*1e-6)
    surf=np.unique(S);sm=np.zeros(len(xyz),bool);sm[surf]=1
    F=np.zeros((len(xyz),3));mark=np.zeros(len(xyz),bool)
    fx=fix(xyz)&sm;mark|=fx;assert fx.sum()>5,name+' sabit yuzey yok'
    for sel,f in loads:
        m=sel(xyz)&sm;assert m.sum()>5,name+' yuk yuzeyi yok';F[m]+=np.outer(w[m]/w[m].sum(),f);mark|=m
    # govde merkezine gore dis normal
    for sel,p in pres:
        m=sel(cen,nn/ar[:,None]);assert m.sum()>3
        for k in(3,4,5):np.add.at(F,S[m,k],-nn[m]*p/3)
    job=wd+name;E,nu=E_[mat]
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NA\n');[o.write(f'{i+1},{x:.5f},{y:.5f},{z:.5f}\n') for i,(x,y,z) in enumerate(xyz)]
        o.write('*ELEMENT,TYPE=C3D10,ELSET=EA\n');[o.write(','.join(str(v+1) for v in(*e[:8],e[9],e[8]))+'\n') for i,e in enumerate(T) if not o.write(f'{i+1},')==0]
        o.write('*NSET,NSET=FX\n');[o.write(f'{i+1}\n') for i in np.where(fx)[0]]
        o.write(f'*MATERIAL,NAME=M\n*ELASTIC\n{E},{nu}\n*SOLID SECTION,ELSET=EA,MATERIAL=M\n*STEP\n*STATIC\n*BOUNDARY\nFX,1,3\n*CLOAD\n')
        for i in np.where(np.abs(F).sum(1)>0)[0]:
            for d in range(3):
                if F[i,d]:o.write(f'{i+1},{d+1},{F[i,d]:.6g}\n')
        o.write('*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
    r=subprocess.run(['ccx',name],cwd=wd,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'2'});U=np.zeros((len(xyz),3));Sg=np.zeros((len(xyz),6));mode=None
    for l in open(job+'.frd'):
        if l[:3]==' -4':mode=l.split()[1]
        elif l[:3]==' -3':mode=None
        elif l[:3]==' -1' and mode in('DISP','STRESS'):
            i=int(l[3:13])-1;v=[float(l[13+12*k:25+12*k]) for k in range(3 if mode=='DISP' else 6)]
            if mode=='DISP':U[i]=v
            else:Sg[i]=v
    s=Sg;vm=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3]**2+s[:,4]**2+s[:,5]**2))
    # baglanti/yuk yuzeylerine 1 eleman mesafe disi
    from scipy.spatial import cKDTree
    d=cKDTree(xyz[mark]).query(xyz)[0] if mark.any() else np.full(len(xyz),1e9);far=d>size*.8
    np.savez_compressed(job+'.npz',xyz=xyz.astype('f4'),S=S,vm=vm.astype('f4'),U=U.astype('f4'));[os.remove(job+e) for e in('.inp','.frd','.dat','.sta','.cvg','.12d') if os.path.exists(job+e)]
    R=dict(name=name,dugum=len(xyz),eleman=len(T),vm=float(np.percentile(vm[far],99.95)),vm_tepe=float(vm.max()),u=float(np.linalg.norm(U,axis=1).max()),konum=xyz[far][np.argmax(vm[far])].round(0).tolist());print({k:(round(v,2) if isinstance(v,float) else v) for k,v in R.items()},flush=True);return R
def bore(x,y,r,tol=.35,z=None):
    return lambda q:(abs(np.hypot(q[:,0]-x,q[:,1]-y)-r)<tol)&((q[:,2]>z[0])&(q[:,2]<z[1]) if z else True)
