"""Arka suspansiyon: salincak + kulbutor + baglanti kolu. Teker hareketine gore amortisor boyu ve oran."""
import numpy as np,json,sys
from scipy.optimize import brentq
O=np.array([-170,400.]);AX=np.array([-720,325.]);SF=np.array([-85,715.]);LF=np.array([-170,300.])   # salincak pivotu, aks, amortisor ust, kol sasi noktasi
def model(P,S,K):
    P,S,K=map(np.array,(P,S,K));Lk=np.linalg.norm(K-LF)
    rot=lambda v,a:np.array([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)])
    def st(a,b0):   # a: salincak acisi (rad, - = teker yukari)
        p=O+rot(P-O,a);f=lambda b:np.linalg.norm(p+rot(K-P,b)-LF)-Lk
        g=np.linspace(b0-.5,b0+.5,201);v=[f(x) for x in g];c=[brentq(f,g[i],g[i+1]) for i in range(200) if v[i]*v[i+1]<=0]
        if not c:return None
        b=min(c,key=lambda x:abs(x-b0));return p+rot(S-P,b),b,O+rot(AX-O,a)
    R=[]
    for sg in(1,-1):
        b=0;
        for a in np.arange(0,.5,.01)*sg:
            r=st(a,b)
            if r is None:break
            s,b,ax=r;R.append((ax[1]-AX[1],np.linalg.norm(s-SF),np.degrees(b)))
    R=sorted(set(R));return np.array(R)
if __name__=='__main__':
    P,S,K=(-280,365),(-205,385),(-250,300);R=model(P,S,K);w,l=R[:,0],R[:,1];mr=-np.gradient(l,w);k_=160.;pre=8.;G=[]
    print('teker(mm)  amortisor boyu  oran  teker kuvveti(N)')
    for t in range(-90,161,25):
        L=np.interp(t,w,l);m=np.interp(t,w,mr);F=k_*(np.interp(-90,w,l)-L+pre)*m;G.append([t+90,round(float(L),1),round(1/float(m),2),round(float(F))]);print(*G[-1])
    json.dump(dict(tablo=G,strok=float(np.interp(-90,w,l)-np.interp(160,w,l))),open('work/kinematik.json','w'));print('strok',np.interp(-90,w,l)-np.interp(160,w,l))
