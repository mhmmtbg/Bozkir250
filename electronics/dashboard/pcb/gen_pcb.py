import pcbnew as K,sys
from design import P,W,H
FL='/usr/share/kicad/footprints/';mm=K.FromMM;V=lambda x,y:K.VECTOR2I(mm(100+x),mm(60+y))
def main():
    b=K.BOARD();b.SetCopperLayerCount(4);b.SetLayerType(K.In1_Cu,K.LT_POWER);b.SetLayerType(K.In2_Cu,K.LT_POWER);ds=b.GetDesignSettings();ds.m_TrackMinWidth=mm(.13);ds.m_ViasMinSize=mm(.5);ds.m_MinThroughDrill=mm(.2);ds.m_CopperEdgeClearance=mm(.3);ds.SetBoardThickness(mm(1.6)) 
    nc=ds.m_NetSettings.m_DefaultNetClass;nc.SetClearance(mm(.15));nc.SetTrackWidth(mm(.18));nc.SetViaDiameter(mm(.55));nc.SetViaDrill(mm(.3))
    N={}
    for p in P.values():
        for n in p['nets'].values():
            if n not in N:N[n]=K.NETINFO_ITEM(b,n);b.Add(N[n])
    pw=K.NETCLASS('Guc');pw.SetClearance(mm(.2));pw.SetTrackWidth(mm(.5));pw.SetViaDiameter(mm(.7));pw.SetViaDrill(mm(.35));ds.m_NetSettings.m_NetClasses['Guc']=pw
    for n in('KL30','VF','VP','SW5','+5V','SW3','SWL','LEDA','VUSB'):
        N[n].SetNetClass(pw)
    for i,(a,bq) in enumerate([((3,0),(W-3,0)),((W,3),(W,H-3)),((W-3,H),(3,H)),((0,H-3),(0,3))]):
        s=K.PCB_SHAPE(b);s.SetShape(K.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*bq));s.SetLayer(K.Edge_Cuts);s.SetWidth(mm(.1));b.Add(s)
    for c,a,m,e in [((3,3),(0,3),(.8787,.8787),(3,0)),((W-3,3),(W-3,0),(W-.8787,.8787),(W,3)),((W-3,H-3),(W,H-3),(W-.8787,H-.8787),(W-3,H)),((3,H-3),(3,H),(.8787,H-.8787),(0,H-3))]:
        s=K.PCB_SHAPE(b);s.SetShape(K.SHAPE_T_ARC);s.SetArcGeometry(V(*a),V(*m),V(*e));s.SetLayer(K.Edge_Cuts);s.SetWidth(mm(.1));b.Add(s)
    for r,p in P.items():
        l,n=p['fp'].split(':');f=K.FootprintLoad(FL+l+'.pretty',n);f.SetFPID(K.LIB_ID(l,n));f.SetReference(r);f.SetValue(p['val']);b.Add(f)
        x,y,a=p['at'][:3];f.SetPosition(V(x,y));f.SetOrientationDegrees(a)
        if len(p['at'])>3:f.Flip(V(x,y),False)
        f.Reference().SetTextSize(K.VECTOR2I(mm(.8),mm(.8)));f.Reference().SetTextThickness(mm(.12));f.Value().SetVisible(False)
        for q in f.Pads():
            if q.GetNumber() in p['nets']:q.SetNet(N[p['nets'][q.GetNumber()]])
            elif q.GetNumber()=='MP':q.SetNet(N['GND'])
    def zone(net,layer,pr,pts=None):
        z=K.ZONE(b);z.SetLayer(layer);z.SetNet(N[net]);z.SetAssignedPriority(pr);o=z.Outline();o.NewOutline()
        for x,y in pts or [(.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)]:o.Append(V(x,y))
        z.SetLocalClearance(mm(.2));z.SetMinThickness(mm(.2));z.SetThermalReliefGap(mm(.25));z.SetThermalReliefSpokeWidth(mm(.35));z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z)
    zone('GND',K.In1_Cu,0);zone('+3V3',K.In2_Cu,0)
    # anten yasak bolgesi
    z=K.ZONE(b);z.SetIsRuleArea(True);z.SetDoNotAllowCopperPour(True);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False);s=K.LSET();[s.AddLayer(q) for q in(K.F_Cu,K.In1_Cu,K.In2_Cu,K.B_Cu)];z.SetLayerSet(s);o=z.Outline();o.NewOutline()
    for x,y in[(0,24),(9.6,24),(9.6,48.5),(0,48.5)]:o.Append(V(x,y))
    b.Add(z)
    t=K.PCB_TEXT(b);t.SetText('BOZKIR 250 GOSTERGE  Rev A  2026-12-25  KONSEPT');t.SetPosition(V(78,73.8));t.SetLayer(K.F_SilkS) if False else t.SetLayer(K.B_SilkS);t.SetMirrored(True);t.SetTextSize(K.VECTOR2I(mm(1.4),mm(1.4)));t.SetTextThickness(mm(.2));b.Add(t)
    K.SaveBoard('bozkir250_dash.kicad_pcb',b);b=K.LoadBoard('bozkir250_dash.kicad_pcb')
    # yerlesim cakismasi
    F=list(b.GetFootprints());bad=[]
    for i,f in enumerate(F):
        for g in F[i+1:]:
            if f.GetLayer()!=g.GetLayer():continue
            A,B=f.GetCourtyard(f.GetLayer()),g.GetCourtyard(g.GetLayer())
            if A.OutlineCount() and B.OutlineCount():
                q=K.SHAPE_POLY_SET(A);q.BooleanIntersection(B,K.SHAPE_POLY_SET.PM_FAST)
                if q.Area()>0:bad.append((f.GetReference(),g.GetReference()))
    print('ayak izi cakismasi',bad)
    for f in F:
        bx=f.GetBoundingBox(False,False);x0,y0,x1,y1=[K.ToMM(v) for v in(bx.GetLeft(),bx.GetTop(),bx.GetRight(),bx.GetBottom())]
        if x0<100 or y0<60 or x1>100+W or y1>60+H:print('kenar disi',f.GetReference(),round(x0-100,1),round(y0-60,1),round(x1-100,1),round(y1-60,1))
    import fanout;fanout.run(b);K.SaveBoard('bozkir250_dash.kicad_pcb',b);K.ExportSpecctraDSN(b,'dash.dsn')
main()
