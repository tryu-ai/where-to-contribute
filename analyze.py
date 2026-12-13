"""Recreate tables from public group counts with the Python standard library."""
from pathlib import Path
import argparse,json,math,statistics,datetime as dt
from collections import Counter
from collect import COLUMNS, WINDOWS,config,BASE
YEARS=sorted(WINDOWS)
MODES=('outside','drafts','user','small')
CATS=('n','m28','m7','r7','r7high','union','unionhigh')
def valid(r):
    if set(r)!={'repo','area','year','window','counts','total','observed','columns'}:
        raise ValueError('Expected only aggregate columns')
    assert r['columns']==COLUMNS and r['window']==list(WINDOWS[r['year']])
    assert dt.datetime.fromisoformat(r['observed']).date()>dt.date.fromisoformat(r['window'][1])+dt.timedelta(days=28)
    assert sum(row[-1] for row in r['counts'])==r['total']
    assert len(set(tuple(c[:-1]) for c in r['counts']))==len(r['counts'])
    for g,d,s,rv,u,m,n in r['counts']:
        assert g in ('outside','team','unknown','other') and d in (0,1) and s in (0,1) and rv in (-1,0,1)
        assert u in (0,1) and m in (0,1) and u<=m and n>=1
        assert all(type(i)==int for i in [d,s,rv,u,m,n])
def extract(folder):
    out=[]
    for area,names in config().items():
        for repo in names:
            for year in YEARS:
                path=folder/(repo.replace('/','--')+'__'+year+'.json')
                r=json.loads(path.read_text())
                assert (r['area'],r['repo'],r['year'])==(area,repo,year)
                valid(r)
                out.append(r)
    return out
def count(r,mode):
    assert mode in MODES
    result=Counter()
    for g,d,s,rv,w,m,f in r['counts']:
        if g=='other' or (mode!='user' and g!='outside') or (mode!='drafts' and d) or (mode=='small' and not s):continue
        result.update(n=f,m28=f*m,m7=f*w,r7=f*(rv==1),r7high=f*(rv!=0),union=f*(rv==1 or w==1),unionhigh=f*(rv!=0 or w==1))
    return {k:result[k] for k in CATS}
def pct(a):
    return 100*a['m28']/a['n'] if a['n'] else None
def interval(a):
    if not a['n']:return None
    z=1.959963984540054
    n=a['n'];p=a['m28']/n
    c=(p+z*z/(2*n))/(1+z*z/n)
    m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [round(max(0,100*(c-m)),3),round(min(100,100*(c+m)),3)]
def summarize(rs):
    pair=[r for r in rs if min(c['n'] for c in r)>=20]
    dif=[pct(b)-pct(a) for a,b in pair]
    def pooled(rows):
        return [{k:sum(row[i][k] for row in rows) for k in CATS} for i in (0,1)]
    return dict(total=pooled(rs),matched=pooled(pair),paired=len(pair),up=sum(d>1e-10 for d in dif),down=sum(d< -1e-10 for d in dif),median=round(statistics.median(dif),4) if dif else None)
def report(data):
    lookup={(r['repo'],r['year']):r for r in data}
    assert len(lookup)==len(data)==sum(map(len,config().values()))*2
    rows=[]
    for area,names in config().items():
        for repo in names:
            rs=[lookup[(repo,y)] for y in YEARS]
            for r in rs:
                valid(r)
                assert r['area']==area
            row=dict(repo=repo,area=area,total=[r['total'] for r in rs])
            for mode in MODES:
                row[mode]=[count(r,mode) for r in rs]
            row['interval']=[interval(c) for c in row['outside']]
            rows.append(row)
    subsets={m:summarize([r[m] for r in rows]) for m in MODES}
    top=sorted(rows,key=lambda r:-r['outside'][1]['n'])
    influence={str(i):dict(excluded=[r['repo'] for r in top[:i]],**summarize([r['outside'] for r in top[i:]])) for i in [1,3,5]}
    jack=[summarize([r['outside'] for r in rows if r!=exclude])['median'] for exclude in rows]
    return dict(years=YEARS,windows=WINDOWS,areas={g:summarize([r['outside'] for r in rows if r['area']==g]) for g in config()},modes=subsets,influence=influence,leaveout=[min(jack),max(jack)] if all(v is not None for v in jack) else None,rows=rows)
def compact(data):return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path)
    parser.add_argument('--out',type=Path,default=BASE)
    opt=parser.parse_args()
    data=extract(opt.input) if opt.input else json.loads((BASE/'cohorts.json').read_text())
    s=report(data);opt.out.mkdir(exist_ok=True,parents=True)
    if opt.input:(opt.out/'cohorts.json').write_text(compact(data))
    (opt.out/'summary.json').write_text(compact(s))
    print('All PRs',sum(r['total'] for r in data),'records',len(data))
    def desc(k,a):
        def f(pair):return ' '.join(str(c['m28'])+'/'+str(c['n'])+' ('+(('%0.2f'%pct(c)) if c['n'] else 'NA')+')' for c in pair)
        print(k,a['paired'],a['median'],a['up'],a['down'],f(a['total']),f(a['matched']))
    for sub in ['modes','influence','areas']:
        for k,a in s[sub].items():desc(k,a)
    print('Leave one out',s['leaveout'],s['influence']['5']['excluded'])
    print('Outside',s['modes']['outside']['total'])
    print('Eligible',[(r['repo'],r['outside'][1]['m28'],r['outside'][1]['n']) for r in s['rows'] if r['outside'][1]['n']>=20 and r['outside'][1]['m28']>=5])
if __name__=='__main__':main()
