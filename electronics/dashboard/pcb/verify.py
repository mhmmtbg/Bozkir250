import xml.etree.ElementTree as ET
from design import P
got={(n.get('ref'),n.get('pin')):x.get('name') for x in ET.parse('net.xml').findall('.//net') for n in x}
bad=[(r,k,n,got.get((r,k))) for r,p in P.items() for k,n in p['nets'].items() if (got.get((r,k)) or '').lstrip('/')!=n];print('sema-net uyusmazligi',len(bad),bad[:10])
c={}
for r,p in P.items():
    for k,n in p['nets'].items():c.setdefault(n,[]).append(r+'.'+k)
print('tek uclu net',[n for n,v in c.items() if len(v)<2],'net',len(c))
