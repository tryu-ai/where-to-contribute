"""Independent reconstruction from published bins with SQLite. No API calls."""
import json
import sqlite3
import statistics
from pathlib import Path
from fractions import Fraction

D=Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:')
db.execute('CREATE TABLE pr (repo text, y text, grp text, draft int, sm int, rv int, m7 int, m28 int)')
rows=json.loads((D/'cohorts.json').read_text())
ref=json.loads((D/'summary.json').read_text())
for r in rows:
    for *fields,count in r['counts']:
        db.executemany('INSERT INTO pr VALUES(?,?,?,?,?,?,?,?)',[(r['repo'],r['year'],*fields)]*count)
assert db.execute('SELECT count(*) FROM pr').fetchone()==(27199,)
tests={'outside':"grp='outside' AND draft=0",'drafts':"grp='outside'",'user':"grp IN ('team','outside','unknown') AND draft=0",'small':"grp='outside' AND sm=1 AND draft=0"}
totals=[]
for mode,where in tests.items():
    sql="""SELECT COUNT(*),COUNT(*) FILTER (WHERE m28),COUNT(*) FILTER (WHERE m7),
       COUNT(*) FILTER(WHERE rv=1),COUNT(*) FILTER(WHERE rv IN (-1,1)),
       COUNT(*) FILTER(WHERE rv=1 OR m7),COUNT(*) FILTER(WHERE rv IN (-1,1) OR m7)
       FROM pr WHERE """+where
    cols=['n','m28','m7','r7','r7high','union','unionhigh']
    gaps=[];double=0
    for row in ref['rows']:
        for year,record in zip(ref['years'],row[mode]):
            got=db.execute(sql+' AND repo=? AND y=?',(row['repo'],year)).fetchone()
            assert dict(zip(cols,got))==record
        a,b=row[mode]
        if min(a['n'],b['n'])>=20:
            change=Fraction(b['m28'],b['n'])-Fraction(a['m28'],a['n'])
            gaps.append(change)
            double+=int(change<0 and b['m28']>a['m28'])
    v=ref['modes'][mode]
    assert len(gaps)==v['paired']
    assert sum(t>0 for t in gaps)==v['up'] and sum(t<0 for t in gaps)==v['down']
    assert round(float(statistics.median(gaps)*100),4)==v['median']
    for y,line in zip(ref['years'],v['total']):
        assert dict(zip(cols,db.execute(sql+' AND y=?',(y,)).fetchone()))==line
    print(mode,len(gaps),v['median'],'higher count but lower share',double)
    totals.append(double)
assert totals==[13,13,14,9]
print('Verified 60 repositories × 2 windows × 4 cohorts × 7 counts')
