(()=>{
'use strict'
const $=k=>document.getElementById(k),el=(t,s,cl)=>{const e=document.createElement(t);if(s!==undefined)e.textContent=s;if(cl)e.className=cl;return e}
const put=(k,s)=>$(k).textContent=s,headers=Array.from(document.querySelectorAll('[data-zh]'),n=>[n,n.textContent])
const {stats:S,policy:P}=payload
const rows=S.rows.slice().sort((a,b)=>a.repo.toLowerCase().localeCompare(b.repo.toLowerCase(),'en')),guides=P.guides
const specific=/^#(zh|en)\/([a-zA-Z0-9_.-]+\/[a-zA-Z0-9_.-]+)$/.exec(location.hash)
let mode='outside',lang=location.hash.startsWith('#zh')?'zh':(location.hash.startsWith('#en')?'en':/^zh/i.test(navigator.language)?'zh':'en'),z=(zh,en)=>lang==='zh'?zh:en
const areas={all:['全部方向','All areas'],robotics:['机器人','Robotics'],ml:['模型与工具','ML tooling'],vision:['视觉','Vision'],geo:['地理信息','Geospatial'],agent:['智能体与评测','Agents & evals']}
const types={all:['全部条件','All checks'],limited:['限制外部提交','Restricted PRs'],gate:['先确认或指派','Approval first'],human:['本人参与','Human involvement'],proof:['测试与用例','Proof & tests'],signature:['许可协议','Agreement'],review:['核对流程','Review rules'],pointer:['另查指南','Linked guide'],unknown:['尚未确认','Unverified']}
const modes={outside:['外部标签','Outside label'],drafts:['含草稿','With drafts'],user:['所有用户账户','All user accounts'],small:['小改动','Small changes']}
const aliases={'modelcontextprotocol/python-sdk':'MCP','openai/openai-agents-python':'Agents SDK','huggingface/lerobot':'lerobot 机械臂','OpenDCAI/DataFlow':'dataflow'}
const initial='openai/openai-agents-python',find=r=>rows.find(x=>x.repo===r)
let selected=specific&&find(specific[2])?specific[2]:initial
const label=pair=>z(...pair),num=x=>x.toLocaleString('en-US')
const pc=r=>r.n?100*r.m28/r.n:null
const pct=v=>v===null?'—':v.toFixed(1)+'%'
const pp=v=>(v>0?'+':'')+v.toFixed(2)+z(' 个百分点',' pp')
const fraction=(r,key='m28')=>num(r[key])+' / '+num(r.n)
function resetSelect(id,opts,selected){
 const e=$(id);e.replaceChildren()
 for(const [k,s] of Object.entries(opts))e.add(new Option(label(s),k))
 e.value=Object.hasOwn(opts,selected)?selected:Object.keys(opts)[0]
}
function options(){
 for(const [n,en] of headers)n.textContent=z(n.dataset.zh,en)
 document.documentElement.lang=lang;document.title=z('OpenRoute · 开源项目贡献指南','OpenRoute · Check before you code')
 put('language',z('EN','中文'))
 resetSelect('area',areas,$('area').value)
 resetSelect('kind',types,$('kind').value)
 resetSelect('cohort',modes,mode)
 put('fixedNote',z('“外部标签”只表示查询时的 GitHub 账户关系。默认排除当时仍是草稿的 PR。样本少于 20 时仅展示计数。','“Outside” refers to the GitHub relationship label when observed. Drafts at observation are excluded by default. Below 20 only counts are shown.'))
}
function link(url,name){
 const a=el('a',name+' ↗');a.href=url;a.target='_blank';a.rel='noreferrer';return a
}
function show(row){
 $('choose').hidden=!!row;$('detail').hidden=!row
 if(!row)return
 const r=row.repo,g=guides[r],repo='https://github.com/'+r
 put('current',r);put('opinion',g[lang]);put('topic',label(areas[row.area]));put('badge',label(types[g.kind]));$('badge').dataset.k=g.kind
 $('sources').replaceChildren();$('act').replaceChildren()
 for(const [i,file] of g.paths.entries()){
  const live=link(repo+'/blob/'+g.branch+'/'+file,z('现行文件 ','Live ')+(g.paths.length>1?(i+1)+' · ':'')+file.split('/').pop())
  $('sources').append(live,link(repo+'/blob/'+g.commit+'/'+file,z('快照','Snapshot')+(g.paths.length>1?' '+(i+1):'')))
 }
 const inspect=[['',z('仓库','Repository')],['/issues?q=is%3Aissue+is%3Aopen',z('查问题','Issues')],['/pulls?q=is%3Apr+is%3Aopen',z('查重复 PR','Open PRs')]]
 if(r==='modelcontextprotocol/python-sdk')inspect.push(['/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22','Help wanted'])
 for(const [tail,text] of inspect)$('act').append(link(repo+tail,text))
 $('act').append(link('https://tryu-ai.github.io/where-to-contribute/#'+lang+'/'+r,z('此项目直接链接','Link to this project')))
 $('compare').replaceChildren();$('counts').replaceChildren()
 const group=row[mode],years=S.years
 function countEntry(tt,a,b){const tr=el('tr');[tt,a,b].forEach(x=>tr.append(el('td',x)));$('counts').append(tr)}
 group.forEach((v,i)=>{
   const card=el('div',undefined,'year')
   card.append(el('small',years[i]+z(' · 28 天',' · 28 days')),el('strong',v.n>=20?pct(pc(v)):v.n?fraction(v):'—'))
   card.append(el('p',v.n>=20?fraction(v)+z(' 合并',' merged'):v.n?z('合并数 / 样本量','Merged / eligible'):z('该口径无样本','No eligible PRs')))
   $('compare').append(card)
 })
 const [l,r2]=group,ok=Math.min(l.n,r2.n)>=20
 put('delta',ok?z('合并比例变化 ','Share change ')+pp(pc(r2)-pc(l)):z('两期均达到 20 才比较比例。','Both windows need 20 for a share comparison.'))
 put('seven',r2.n?z('2026 年窗口 · 7 天内有正式评审或合并 ','2026 window · formal review or merge by day 7 ')+num(r2.union)+(r2.unionhigh>r2.union?'–'+num(r2.unionhigh):'')+' / '+num(r2.n):z('没有分母，不能推断概率为零。','An empty cohort does not establish a zero chance.'))
 countEntry(z('全部公开 PR','All visible PRs'),...row.total.map(num))
 for(const [k,t] of [['n',z('入选','Eligible')],['m28',z('28 天合并','Merged by 28d')],['m7',z('7 天合并','Merged by 7d')],['r7',z('7 天正式评审','Formal review by 7d')],['union',z('7 天两者之一','Either by 7d')]]){
  countEntry(t,...group.map(v=>num(v[k])+(v[k+'high']>v[k]?'–'+num(v[k+'high']):'')))
 }
 if(mode==='outside')countEntry(z('描述性区间','Descriptive band'),...row.interval.map((a,i)=>group[i].n>=20?a.map(v=>v.toFixed(1)+'%').join(' – '):'—'))
 put('sampleText',z('默认样本显示 28 天比例的 95% Wilson 参考区间。相关 PR 和同一作者的重复提交会破坏独立性。正式评审只计用户账户的批准或请求修改。','Default sample shows a descriptive 95% Wilson interval for 28-day merges. Same-author and related PRs need not be independent. Formal review means a User account approved or requested changes.'))
}
function chooseRepo(repo,focus=false){
 $('area').value='all';$('kind').value='all';$('name').value='';selected=repo;filter(true)
 if(focus)$('browse').scrollIntoView()
}
function filter(scroll=false){
 const q=$('name').value.trim().toLowerCase(),a=$('area').value,k=$('kind').value
 const list=rows.filter(r=>(a==='all'||r.area===a)&&(k==='all'||guides[r.repo].kind===k)&&[r.repo,aliases[r.repo]||'',...areas[r.area]].join(' ').toLowerCase().includes(q))
 if(!list.some(r=>r.repo===selected))selected=list[0]?.repo||''
 put('hits',list.length+z(' 个项目',' projects'))
 const choices=$('choices');choices.replaceChildren()
 let picked=null
 for(const r of list){
  const b=el('button',undefined,'option')
  b.append(el('span',r.repo),el('small',label(types[guides[r.repo].kind])))
  b.setAttribute('aria-pressed',String(r.repo===selected))
  if(r.repo===selected)picked=b
  b.onclick=()=>{
   selected=r.repo;show(r)
   for(const node of choices.children)node.setAttribute('aria-pressed',String(node===b))
   if(innerWidth<851)$('selection').scrollIntoView({block:'nearest'})
  }
  choices.append(b)
 }
 if(picked&&scroll)choices.scrollTop=picked.getBoundingClientRect().top-choices.getBoundingClientRect().top+choices.scrollTop-9
 else if(!scroll)choices.scrollTop=0
 show(find(selected))
}
function readMode(next){mode=next;$('cohort').value=mode;show(find(selected));overview()}
function overview(){
 const matched=rows.filter(r=>r[mode].every(v=>v.n>=20))
 const subset=S.modes[mode],downs=matched.filter(r=>pc(r[mode][0])>pc(r[mode][1])+1e-10)
 const contrast=downs.filter(r=>r[mode][0].m28<r[mode][1].m28)
 if(downs.length!==subset.down||matched.length!==subset.paired)throw new Error('Cohort mismatch')
 put('studytext',z('当前选择“','Selected sample · ')+label(modes[mode])+z('”。每个项目算一次。即便合并的份数增加，当提交增长更快时，合并比例仍会下降。','. Count each project once. Even if more PRs merge, the share can fall when submissions rise faster.'))
 put('down',downs.length+' / '+matched.length);put('upcount',contrast.length+' / '+downs.length);put('median',pp(subset.median))
 $('studyModes').replaceChildren()
 for(const [key,v] of Object.entries(modes)){
  const b=el('button',label(v));b.onclick=()=>readMode(key);b.setAttribute('aria-pressed',String(key===mode));$('studyModes').append(b)
 }
 const keys=el('div',undefined,'keys');for(const v of ['0%','50%','100%'])keys.append(el('span',v))
 $('chartTop').replaceChildren(el('span',z('项目','Repository')),keys,el('span','2025 → 2026'))
 $('chart').replaceChildren()
 for(const row of matched){
   const [a,b]=row[mode].map(pc),button=el('button',undefined,'chartrow')
   const line=el('span',undefined,'track'),point=(cl,x)=>{const e=el('i',undefined,cl);e.style.left=x+'%';line.append(e);return e}
   point('bar',Math.min(a,b)).style.width=Math.abs(a-b)+'%';point('dot start',a);point('dot',b)
   const text=pct(a)+' → '+pct(b)
   button.append(el('span',row.repo),line,el('b',text));button.dataset.dir=b>a?'up':'down'
   button.title=row.repo+' · '+row[mode].map(v=>fraction(v)).join(' → ');button.onclick=()=>chooseRepo(row.repo,true);$('chart').append(button)
 }
 const pooled=rs=>rs.map(g=>fraction(g)+' ('+pct(pc(g))+')').join(' → ')
 put('totals',z('全 60 个项目合并计算，','Pooled across 60 repositories, ')+pooled(subset.total)+z('。仅保留图中的项目再汇总，','. Pooling only the plotted projects, ')+pooled(subset.matched)+z('。这些数按 PR 数量加权。','. These rates weight each PR equally.'))
 $('checks').replaceChildren()
 for(const [k,v] of Object.entries({...S.modes,omit:S.influence['5']})){
   const name=k==='omit'?z('默认去掉最大五项','Default minus five largest'):label(modes[k])
   const tr=el('tr')
   for(const val of [name,v.paired,v.down,v.up,pp(v.median)])tr.append(el('td',val))
   $('checks').append(tr)
 }
 put('jack',z('按 2026 年外部标签样本量移去前五个项目。默认口径每次移去一个项目时，中位数范围为 ','Five largest by 2026 default sample size removed in the last row. Removing one project at a time in the default sample gives median changes from ')+S.leaveout.map(pp).join(z(' 到 ',' to '))+z('。','.'))
}
function definitions(){
 const d=[
  [z('1 · 项目如何选取','1 · Selection'),z('手选 60 个项目。创建日期为 UTC 2025.10.13–11.09 与 2026.10.12–11.08。均为连续四周，追踪从每个 PR 创建时起的 7 或 28 个完整日。2026.12.13 UTC 读取公开记录。','60 deliberately selected projects. Creation dates in UTC, 13 Oct–9 Nov 2025 and 12 Oct–8 Nov 2026. Four full weeks each, then 7 or 28 complete days from each opening. Observed 13 Dec 2026 UTC.')],
  [z('2 · 标签不等同身份','2 · Labels are imperfect'),z('外部标签指 User 账户被标作 CONTRIBUTOR、FIRST_TIMER、FIRST_TIME_CONTRIBUTOR 或 NONE。私下合作、成员隐藏、机器人使用普通账号和事后角色变化均不可见。不能理解为新手、自愿贡献者或项目外人员。','The outside label selects User accounts marked CONTRIBUTOR, FIRST_TIMER, FIRST_TIME_CONTRIBUTOR or NONE. Private membership, automation and later relationship changes can mislead. We cannot infer employment, seniority or first-time status.')],
  [z('3 · 换个口径','3 · Alternative samples'),z('默认不含查询时仍是草稿的记录。“含草稿”重新计入该组草稿。“所有用户账户”取所有非草稿 User。“小改动”限默认组中增删合计不超过 100 行、修改至多 5 个文件。','Default excludes drafts at lookup. With drafts restores such outside-labelled PRs. All user accounts includes non-draft User authors regardless of association. Small changes restrict the default cohort to ≤100 lines touched and ≤5 files.')],
  [z('4 · 衡量不到什么','4 · No claim about cause'),z('至多读取前 20 个批准或请求修改的正式评审。存在不确定时给出上下界。不计普通留言和机器人评审。比例变化可能来自流程、组成或项目阶段，不能归因于 AI，也无法预测某个人的合并、收入或影响力。','At most the first 20 approvals or change requests are examined. Uncertain counts show bounds. Informal comments and bot reviews are excluded. Workflow, mix or project stage may change these rates. They cannot identify an AI effect or predict personal results.')]]
 $('definitions').replaceChildren()
 for(const [title,body] of d){const article=el('div');article.append(el('h3',title),el('p',body));$('definitions').append(article)}
}
function render(){options();filter(true);overview();definitions()}
$('reset').onclick=()=>{mode='outside';selected=initial;$('area').value='all';$('kind').value='all';$('name').value='';render()}
$('area').onchange=$('kind').onchange=()=>filter(true)
$('name').oninput=()=>filter(false)
$('cohort').onchange=()=>readMode($('cohort').value)
for(const b of document.querySelectorAll('[data-p]'))b.onclick=()=>chooseRepo(b.dataset.p)
$('language').onclick=()=>{lang=lang==='en'?'zh':'en';render()}
render()
})()
