import json,sys
a={p['no']:p for p in json.load(open('/tmp/old.json'))};print(' '.join(p['no'] for p in json.load(open('work/parts.json')) if {k:v for k,v in a.get(p['no'],{}).items() if k!='n'}!={k:v for k,v in p.items() if k!='n'}))
