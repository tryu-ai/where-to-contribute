from pathlib import Path
import json,hashlib,re
from analyze import report
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text())
for line in (D/'plan.sha256').read_text().splitlines():
    h,rel=line.split()
    assert hashlib.sha256((D/rel).read_bytes()).hexdigest()==h
cohorts=read('cohorts.json')
summary=read('summary.json')
assert summary==json.loads(json.dumps(report(cohorts)))
g=read('guidance.json')
assert len(g['guides'])==60 and len(cohorts)==120
assert sum(r['total'] for r in cohorts)==27199
for row in summary['rows']:
    assert re.fullmatch(r'[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+',row['repo'])
    ref=g['guides'][row['repo']]
    assert re.fullmatch(r'[0-9a-f]{40}',ref['commit'])
    assert re.fullmatch(r'[a-zA-Z0-9_.-]+',ref['branch'])
    assert all(re.fullmatch(r'[a-zA-Z0-9/_.-]+',p) and '..' not in p for p in ref['paths'])
ui=D/'ui'
s=(ui/'page.html').read_text()
for kind,body in [('CSS',(ui/'style.css').read_text()),('DATA',json.dumps(dict(stats=summary,policy=g),separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')),('APP',(ui/'app.js').read_text())]:
    key='__'+kind+'__'
    assert s.count(key)==1 and '</script' not in body
    s=s.replace(key,body)
assert not any(q in s for q in ['fetch(','innerHTML','sendBeacon','eval(','localStorage','window.open('])
(D/'index.html').write_text(s)
print('Built',len(s.encode()),'bytes',len(g['guides']),'repositories')
