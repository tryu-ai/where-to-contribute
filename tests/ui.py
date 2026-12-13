"""Read-only UI checks in both languages. No navigation to third parties."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
base=sys.argv[1] if len(sys.argv)>1 else (D/'index.html').as_uri()
g=json.loads((D/'guidance.json').read_text())['guides']
assert sorted(g)==sorted(r['repo'] for r in json.loads((D/'summary.json').read_text())['rows'])
def check(b,w,l):
    ctx=b.new_context(viewport={'width':w,'height':945})
    p=ctx.new_page()
    p.set_default_timeout(3100)
    errors=[];network=[]
    p.on('pageerror',lambda exc:errors.append(str(exc)))
    p.on('request',lambda r:network.append(r.url))
    p.goto(base+'#'+l)
    q=lambda k:p.locator('#'+k)
    t=lambda k:q(k).text_content()
    def right():assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    right()
    assert p.locator('html').get_attribute('lang')==l
    assert t('current')=='openai/openai-agents-python' and '97.9%' in t('compare')
    assert t('down')=='19 / 22' and t('upcount')=='13 / 19'
    for k,n,c in [('small',15,9),('user',27,14),('drafts',23,13),('outside',22,13)]:
        q('cohort').select_option(k)
        assert p.locator('.chartrow').count()==n and t('upcount').split(' / ')[0]==str(c)
        assert p.locator('#studyModes button[aria-pressed=true]').count()==1
        right()
    q('name').fill('not_a_repository')
    assert q('choose').is_visible() and not q('detail').is_visible()
    q('name').fill('mcp')
    assert t('current')=='modelcontextprotocol/python-sdk' and '0 / 67' in t('compare')
    p.locator('#more summary').click()
    assert p.locator('#counts tr').count()==7
    q('language').click()
    assert t('current')=='modelcontextprotocol/python-sdk'
    q('reset').click()
    q('kind').select_option('limited')
    assert p.locator('.option').count()==2
    q('area').select_option('robotics')
    assert q('choose').is_visible()
    p.locator('[data-p="torchgeo/torchgeo"]').click()
    assert q('badge').get_attribute('data-k')=='human'
    assert p.locator('#sources a').count()==6
    p.locator('#studyModes button').last.click()
    assert q('cohort').input_value()=='small'
    p.locator('.chartrow').first.click()
    assert t('current') in g
    q('reset').click()
    q('language').click()
    if w in (1320,320):
        for i in range(60):
            p.locator('.option').nth(i).click()
            name=t('current')
            info=g[name]
            assert t('opinion')==info[l]
            assert p.locator('.option[aria-pressed=true]').count()==1
            assert len(info['paths'])*2==p.locator('#sources a').count()
            urls=p.locator('#sources a').evaluate_all('(x)=>x.map(a=>a.href)')
            for f in info['paths']:
                for r in [info['commit'],info['branch']]:
                    assert 'https://github.com/'+name+'/blob/'+r+'/'+f in urls
            right()
    url=p.locator('#act a').last.get_attribute('href')
    assert url=='https://tryu-ai.github.io/where-to-contribute/#'+l+'/'+t('current')
    if w==390:
        p.goto(base+'#'+l+'/torchgeo/torchgeo')
        p.reload()
        assert t('current')=='torchgeo/torchgeo'
        assert p.locator('html').get_attribute('lang')==l
    assert not errors,errors
    assert all(url.split('#')[0]==base for url in network),network
    print('OK',w,l,flush=True)
    ctx.close()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 for w in (1320,390,768,320):
    for l in ('zh','en'):check(b,w,l)
 b.close()
