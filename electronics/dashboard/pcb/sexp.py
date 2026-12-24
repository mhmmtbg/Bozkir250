import re
SD='/usr/share/kicad/symbols/'
def parse(t):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',t);i=0;st=[[]]
    for k in tok:
        if k=='(':st.append([])
        elif k==')':x=st.pop();st[-1].append(x)
        else:st[-1].append(k)
    return st[0][0]
def dump(x):return '('+' '.join(dump(y) if isinstance(y,list) else y for y in x)+')'
_c={}
def lib(n):
    if n not in _c:_c[n]={s[1].strip('"'):s for s in parse(open(SD+n+'.kicad_sym').read()) if isinstance(s,list) and s[0]=='symbol'}
    return _c[n]
def sym(ref):
    l,n=ref.split(':');s=lib(l)[n];ex=[q for q in s if isinstance(q,list) and q[0]=='extends']
    if ex:
        b=sym(l+':'+ex[0][1].strip('"'));pr={q[1]:q for q in s if isinstance(q,list) and q[0]=='property'};o=[]
        for q in b:
            if isinstance(q,list) and q[0]=='property' and q[1] in pr:o.append(pr[q[1]])
            elif isinstance(q,list) and q[0]=='symbol':q=list(q);q[1]='"'+n+q[1].strip('"')[len(ex[0][1].strip('"')):]+'"';o.append(q)
            else:o.append(q)
        o[1]='"'+n+'"';return o
    return s
def pins(s):
    o=[]
    for q in s:
        if isinstance(q,list) and q[0]=='symbol':
            for p in q:
                if isinstance(p,list) and p[0]=='pin':
                    d={z[0]:z for z in p if isinstance(z,list)};o.append(dict(num=d['number'][1].strip('"'),name=d['name'][1].strip('"'),x=float(d['at'][1]),y=float(d['at'][2]),a=int(float(d['at'][3])) if len(d['at'])>3 else 0,type=p[1],unit=q[1].split('_')[-2]))
    return o
