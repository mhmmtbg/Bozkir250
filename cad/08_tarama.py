"""Hareket taramasi: direksiyon +-38, on suspansiyon 0-165, arka suspansiyon -90/+160 mm. Kablolar esnek oldugu icin haric."""
import sys
sys.argv,args=sys.argv[:1],sys.argv[1:]
from mesh import *
sn,cs=np.sin(.48),np.cos(.48);AX=np.array([-sn,cs,0]);O=np.array([720-65*cs,347-65*sn,0]);s0=lambda p:p['no'].split('-')[0];I=np.hstack([np.eye(3),np.zeros((3,1))])
KAB={'603-19','603-20','604-12','1003-11','604-13'};NAME={p['no']:p['n'] for p in PT}
front=lambda p:s0(p) in('601','602','603','604','605','904','1001','1004') and p['no'] not in KAB|{'602-02','602-03','602-04','602-05','602-06','1001-10'}
def low(p):return s0(p)=='605' or p['no'] in('601-02','601-03','601-04','601-10','601-17','601-18','601-19','604-20') or (s0(p)=='604' and int(p['no'][4:])<=11)
rear=lambda p:s0(p) in('801',) or p['no'] in('802-04','802-05') or (s0(p)=='701' and p['no'] not in('701-02','701-03','701-04','701-05','701-06')) or (s0(p)=='704' and int(p['no'][4:])<=11)
near=lambda p:not front(p) and not rear(p) and p['no'] not in KAB|{'602-02','1002-03','1002-04','802-06','802-07','802-08','802-09','704-12','701-02'} and s0(p) not in('201','202','203','204','207','209','212')
if __name__=='__main__':
    F_=insts(front);H=insts(near);print('hazir',len(F_),len(H),flush=True)
    for d in(0,20,34,35,36,-35):print('direksiyon',d,hit(F_,H,rot(AX,O,d))[:14],flush=True)
    L=[g for g in F_ if low(g[0])];U=[g for g in F_ if not low(g[0]) and not s0(g[0])=='601']
    for s in(90,160):
        M=I.copy();M[:,3]=AX*s
        print('on strok',s,'ust takim',hit(L,U,M)[:12],flush=True)
        for d in(0,19,35,-19):
            R=rot(AX,O,d);Q=R.copy();Q[:,3]=R[:,:3]@M[:,3]+R[:,3];print('  sabit, direksiyon',d,hit(L,H,Q)[:10],flush=True)
    Rr=insts(rear);H=[h for h in H if s0(h[0]) not in('702','703')]
    for dy in(-90,0,80,160):
        ph=-(7.766-np.degrees(np.arcsin((75-dy)/555.09)));print('arka',dy,hit(Rr,H,rot(np.array([0,0,1.]),np.array([-170,400,0.]),ph))[:16],flush=True)
    print('TARAMA BITTI')
