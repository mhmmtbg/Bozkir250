"""GND ve +3V3 yuzey padlerine ic katmana inen via ekler (yonlendirmeden once)."""
import pcbnew as K,math
from design import W,H
mm=K.FromMM;MM=K.ToMM
def run(b):
    pads=[(q,q.GetEffectivePolygon()) for q in b.GetPads()];made=[];miss=[]
    def boxd(q,x,y): # nokta-pad mesafesi
        p=q[1];pt=K.VECTOR2I(mm(x),mm(y))
        if p.Contains(pt):return -1
        return MM(math.sqrt(p.SquaredDistance(pt)))
    def free(x0,y0,x,y,net,rad,me,lay):
        if not(100.8<x<100+W-.8 and 60.8<y<60+H-.8) or(x<110.2 and 83<y<109.2):return False
        n=max(2,int(math.hypot(x-x0,y-y0)/.12))
        for q in pads:
            r=q[0];bb=r.GetPosition()
            if math.hypot(MM(bb.x)-x,MM(bb.y)-y)>9:continue
            dr=r.GetDrillSizeX()
            if boxd(q,x,y)<rad+.2:return False
            if r.GetNetname()!=net and r.IsOnLayer(lay):
                for i in range(n+1):
                    f=i/n
                    if boxd(q,x0+(x-x0)*f,y0+(y-y0)*f)<.15+.18:return False
        for (a,c,N,x1,y1) in made:
            if math.hypot(a-x,c-y)<.62+(.0 if N==net else .15):return False
            if N!=net:
                for i in range(n+1):
                    f=i/n;px,py=x0+(x-x0)*f,y0+(y-y0)*f
                    for j in range(9):
                        g=j/8
                        if math.hypot(px-(x1+(a-x1)*g),py-(c*g+y1*(1-g)))<.5:return False
        return True
    for q in list(pads):
        r=q[0];net=r.GetNetname()
        if net not in('GND','+3V3') or r.GetAttribute()!=K.PAD_ATTRIB_SMD or r.GetParent().GetReference()=='U2' and r.GetNumber()=='9' or r.GetParent().GetReference()=='U1' and r.GetNumber()=='41':continue
        lay=K.B_Cu if r.GetParent().IsFlipped() else K.F_Cu;c=r.GetPosition();x0,y0=MM(c.x),MM(c.y);best=None
        for d in[x*.15 for x in range(5,24)]:
            for k in range(24):
                a=k*math.pi/12;x,y=x0+d*math.cos(a),y0+d*math.sin(a)
                if free(x0,y0,x,y,net,.275,r,lay):best=(x,y);break
            if best:break
        if not best:miss.append(r.GetParent().GetReference()+'.'+r.GetNumber());continue
        x,y=best;made.append((x,y,net,x0,y0));v=K.PCB_VIA(b);v.SetPosition(K.VECTOR2I(mm(x),mm(y)));v.SetWidth(mm(.55));v.SetDrill(mm(.3));v.SetNet(r.GetNet());v.SetLocked(True);b.Add(v)
        t=K.PCB_TRACK(b);t.SetStart(c);t.SetEnd(K.VECTOR2I(mm(x),mm(y)));t.SetWidth(mm(.3 if min(MM(r.GetSizeX()),MM(r.GetSizeY()))>.35 else .2));t.SetLayer(lay);t.SetNet(r.GetNet());t.SetLocked(True);b.Add(t)
    print('via',len(made),'yapilamayan',miss)
