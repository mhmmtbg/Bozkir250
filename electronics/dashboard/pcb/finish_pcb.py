import pcbnew as K,re
b=K.LoadBoard('bozkir250_dash.kicad_pcb');
from sexp import parse
S=parse(re.sub(r'\(string_quote \"\)','',open('dash.ses').read()))
rt=[q for q in S if isinstance(q,list) and q[0]=='routes'][0];res=float([q for q in rt if q[0]=='resolution'][0][2]);u=1e3/res
L={'F.Cu':K.F_Cu,'B.Cu':K.B_Cu,'In1.Cu':K.In1_Cu,'In2.Cu':K.In2_Cu}
P2=lambda x,y:K.VECTOR2I(int(round(float(x)*u)),int(round(-float(y)*u)))
for net in [q for q in rt if q[0]=='network_out'][0][1:]:
    n=b.FindNet(net[1].strip('"'))
    for q in net[2:]:
        if q[0]=='wire':
            p=q[1];c=p[3:]
            for i in range(0,len(c)-3,2):
                t=K.PCB_TRACK(b);t.SetStart(P2(c[i],c[i+1]));t.SetEnd(P2(c[i+2],c[i+3]));t.SetLayer(L[p[1].strip('"')]);t.SetWidth(int(float(p[2])*u));t.SetNet(n);b.Add(t)
        elif q[0]=='via':
            m=re.search(r'_(\d+):(\d+)_um',q[1]);v=K.PCB_VIA(b);v.SetPosition(P2(q[2],q[3]));v.SetWidth(int(m[1])*1000);v.SetDrill(int(m[2])*1000);v.SetNet(n);b.Add(v)
def V(x,y):return K.VECTOR2I(K.FromMM(100+x),K.FromMM(60+y))
from design import W,H
b.GetDesignSettings().m_MinThroughDrill=K.FromMM(.2)
for l in(K.F_Cu,K.B_Cu):
    z=K.ZONE(b);z.SetLayer(l);z.SetNet(b.FindNet('GND'));o=z.Outline();o.NewOutline()
    for x,y in[(.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)]:o.Append(V(x,y))
    z.SetLocalClearance(K.FromMM(.2));z.SetMinThickness(K.FromMM(.2));z.SetThermalReliefGap(K.FromMM(.25));z.SetThermalReliefSpokeWidth(K.FromMM(.35));z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z)
K.ZONE_FILLER(b).Fill(b.Zones());b.BuildConnectivity();K.SaveBoard('bozkir250_dash.kicad_pcb',b)
K.WriteDRCReport(b,'drc.rpt',K.EDA_UNITS_MILLIMETRES,True);t=open('drc.rpt').read();c={}
for m in re.findall(r'^\[(\w+)\]',t,re.M):c[m]=c.get(m,0)+1
print(c,re.findall(r'Found.*',t));print('iz',len([q for q in b.GetTracks() if q.GetClass()=='PCB_TRACK']),'via',len([q for q in b.GetTracks() if q.GetClass()=='PCB_VIA']))
