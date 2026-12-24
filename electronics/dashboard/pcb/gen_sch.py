import uuid,math
from design import P
from sexp import *
_n=[0]
def U():
    _n[0]+=1;return str(uuid.uuid5(uuid.NAMESPACE_DNS,f'bzk{_n[0]}'))
G=1.27;sn=lambda v:round(round(v/G)*G,2)
def main():
    libs={};body=[];groups={};sheet=str(uuid.uuid5(uuid.NAMESPACE_DNS,'bozkir250-dash'))
    for r,p in P.items():groups.setdefault(p['grp'],[]).append(r)
    x0,y0=25,30;colh=0;Wd=800;Ht=560;cx,cy=x0,y0;rowh=0
    for g,rs in groups.items():
        body.append(f'(text "{g}" (at {sn(cx)} {sn(cy-8)} 0) (effects (font (size 3 3) bold) (justify left)))')
        for r in rs:
            p=P[r];s=sym(p['sym']);libs[p['sym']]=s;ps=[q for q in pins(s) if q['unit'] in('0','1')]
            if ps:x_=[q['x'] for q in ps];y_=[q['y'] for q in ps]
            else:x_=y_=[0]
            w=max(x_)-min(x_)+42;h=max(y_)-min(y_)+22
            if cx+w>Wd-20:cx=x0;cy+=rowh;rowh=0
            X=sn(cx+w/2-(max(x_)+min(x_))/2);Y=sn(cy+h/2+(max(y_)+min(y_))/2);cx+=w;rowh=max(rowh,h)
            top=Y-max(y_)-5
            body.append(f'(symbol (lib_id "{p["sym"]}") (at {X} {Y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()}) (property "Reference" "{r}" (at {X+2} {sn(top)} 0) (effects (font (size 1.27 1.27)) (justify left))) (property "Value" "{p["val"]}" (at {X+2} {sn(top+2)} 0) (effects (font (size 1.27 1.27)) (justify left))) (property "Footprint" "{p["fp"]}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) hide)) (property "Datasheet" "~" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) hide)) (property "MPN" "{p["mpn"]}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) hide)) '+' '.join(f'(pin "{q["num"]}" (uuid {U()}))' for q in ps)+f' (instances (project "bozkir250_dash" (path "/{sheet}" (reference "{r}") (unit 1)))))')
            seen=set()
            for q in ps:
                px,py=round(X+q['x'],2),round(Y-q['y'],2);n=p['nets'].get(q['num'])
                if (px,py) in seen:continue
                seen.add((px,py))
                if not n:body.append(f'(no_connect (at {px} {py}) (uuid {U()}))');continue
                a=(q['a']+180)%360;dx,dy=round(math.cos(math.radians(a)))*2.54,-round(math.sin(math.radians(a)))*2.54;ex,ey=round(px+dx,2),round(py+dy,2)
                body.append(f'(wire (pts (xy {px} {py}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid {U()}))')
                body.append(f'(global_label "{n}" (shape passive) (at {ex} {ey} {a}) (effects (font (size 1.27 1.27)) (justify {"right" if a in(180,270) else "left"})) (uuid {U()}))')
        cx=x0;cy+=rowh+14;rowh=0
    L=[]
    for k,s in libs.items():
        s=list(s);s[1]='"'+k+'"';L.append(dump(s))
    o=f'(kicad_sch (version 20230121) (generator eeschema) (uuid {sheet}) (paper "User" {Wd} {int(cy+20)}) (title_block (title "Bozkir 250 gosterge paneli") (date "2026-12-25") (rev "A") (comment 1 "Konsept. Uretim onayi yoktur.")) (lib_symbols {" ".join(L)}) {chr(10).join(body)} (sheet_instances (path "/" (page "1"))))'
    open('bozkir250_dash.kicad_sch','w').write(o);print('sembol',len(P),'yukseklik',cy)
main()
