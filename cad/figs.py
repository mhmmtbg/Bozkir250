import sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def ciz(no,out,lim=None,view=None,ad='',U=0):
    d=np.load(f'work/fea/{no}.npz');X=d['xyz'].astype(float);S=d['S'];vm=d['vm']
    if U:X=X+d['U']*U
    c=X.mean(0);ex=np.ptp(X,0)
    az,el=view or (35,25);a,e=np.radians(az),np.radians(el)
    f=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);r=np.cross([0,1,0],f);r/=np.linalg.norm(r);u=np.cross(f,r)
    T=np.vstack([S[:,[0,3,5]],S[:,[3,1,4]],S[:,[5,4,2]],S[:,[3,4,5]]]);P=np.c_[(X-c)@r,(X-c)@u];z=(X-c)@f;tri=X[T];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    m=n@f>0;T=T[m];sh=.62+.38*np.clip(n[m]@(f*.6+u*.7+r*.3),0,1);o=np.argsort(z[T].mean(1));T=T[o];sh=sh[o];lim=lim or np.percentile(vm,99.8);col=plt.cm.turbo(np.clip(vm[T].mean(1)/lim,0,1));col[:,:3]*=sh[:,None]
    fig,ax=plt.subplots(figsize=(6.4,4.6),dpi=130);ax.add_collection(PolyCollection(P[T],facecolors=col,edgecolors=col,linewidths=.2));ax.autoscale();ax.set_aspect('equal');ax.axis('off')
    cb=fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(0,lim),'turbo'),ax=ax,shrink=.75,pad=.02);cb.set_label('von Mises gerilmesi, MPa');fig.tight_layout();fig.savefig(out);plt.close(fig)
if __name__=='__main__':
    for i,n in enumerate(sys.argv[1:]):ciz(n,f'/tmp/f{i}.png',view=(35,-30) if n=='201-06' else None)
