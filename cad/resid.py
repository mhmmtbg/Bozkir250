import json
PT=json.load(open('work/parts.json'));R=json.load(open('work/residual.json'));R.sort(key=lambda r:-r[2]);seen=set()
for h,g,v in R:
    if (h,g) in seen:continue
    seen.add((h,g))
    if len(seen)<60:print(PT[h]['no'],PT[h]['n'],'×',PT[g]['no'],PT[g]['n'],v)
print(len(seen))
