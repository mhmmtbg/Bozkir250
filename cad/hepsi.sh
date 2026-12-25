#!/bin/sh
# tum hat: kaldigi yerden devam eder
python3 02_finish.py; for i in 1 2 3 4 5 6 7 8; do python3 02_finish.py devam 900; [ -f work/features.json ] && [ $(ls work/feat | wc -l) -ge $(python3 -c "import json;print(sum(p['t']=='İmalat' for p in json.load(open('work/parts.json'))))") ] && break; done
for f in work/pdf/*.pdf; do b=work/cad/$(basename $f .pdf).brep; [ $b -nt $f ] && rm -f $f; done
python3 03_drawings.py; echo HAT BITTI
