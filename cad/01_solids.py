import json,time,os,sys,traceback
from solid import *
from OCP.BRepTools import BRepTools
from multiprocessing import Pool
PT=json.load(open('work/parts.json'));os.makedirs('work/raw',exist_ok=True)
def f(i):
    p=PT[i];t=time.time()
    try:
        s,n=build(p);BRepTools.Write_s(s,f'work/raw/{p["no"]}.brep');b=bbox(s);return dict(no=p['no'],n=p['n'],t=p['t'],vol=vol(s),bb=(b[1]-b[0]).round(2).tolist(),notes=n,dt=round(time.time()-t,1))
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
