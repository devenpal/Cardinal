function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function alerts(){
 return '<div class=grid><article><div class=kicker>Published notices · USC DPS</div><h2>Recent timely warnings</h2><p>Selected notices from the university archive. Check the linked notice for campus and status.</p>'+
 evidence.alerts.map(([d,t,u])=>'<hr><div class=row><a href="'+esc(u)+'">'+esc(t)+'</a><small>'+esc(d)+'</small></div>').join('')+
 '<hr><a href="https://dps.usc.edu/category/alerts/timely-warnings/">All timely warnings</a> · <a href="https://dps.usc.edu/alerts/log/">Current log and 60-day log</a></article>'+
 '<article><div class=kicker>University Park · Clery geography</div><h2>Reported on campus</h2><table><tr><th>Category</th><th>2023</th><th>2024</th><th>2025</th></tr>'+
 evidence.campus.map((r,i)=>'<tr><td>'+names[i+1]+'</td>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+
 '</table><p class=note>USC includes some electric scooters and bikes under motor vehicle theft. The residence hall column is a subset. Never add these counts to LAPD rows.</p><a href="'+evidence.annual+'">2026 annual security report · UPC</a></article></div>'
}
function audit(){
 let table=''
 for(let y of years)for(let f of ['Legacy','NIBRS']){
  let n=sum(data.grid.filter(r=>r[0]===f&&r[1]===y))
  let m=data.months.filter(r=>r[0]===f&&r[1].startsWith(String(y))).reduce((s,r)=>s+r[2],0)
  if(n||m)table+='<tr><td>'+y+' '+f+'</td><td>'+fmt(n)+'</td><td>'+fmt(m)+'</td><td>'+(n===m?'Pass':'Check')+'</td></tr>'
 }
 return '<div class=grid><article><h2>Do both queries agree?</h2><p>Two aggregations of each LAPD feed. Agreement checks arithmetic, not completeness.</p><table><tr><th>Feed</th><th>Cells</th><th>Months</th><th>Check</th></tr>'+table+'</table><hr>'+
 data.urls.map((u,i)=>'<a href="'+esc(u)+'">'+['Legacy grid','Legacy months','NIBRS grid','NIBRS months'][i]+'</a>').join(' · ')+
 '</article><article><h2>Can we link the same report?</h2><p>The <a href="https://dps.usc.edu/2026/11/03/aggravated-assault-32/">Nov 3 warning</a> and the <a href="'+evidence.log+'">Nov 18 rolling log</a> share DPS report 2604240 and the assault category. This is one report across two USC publications.</p><p>Report 2604476 from the Nov 19 notice was not located in that earlier log. Its status remains unresolved.</p><div class=note>No independent LAPD link established. Neither notice adds a row to the map.</div></article></div>'
}
tab('USC alerts',alerts)
tab('Verification',audit)
function policies(){return '<p>Proposed pilots · No causal effect established. <a href="'+evidence.annual+'">USC evidence</a> · <a href="https://www.cdcr.ca.gov/research/recidivism-reports/reports/">CDCR outcome definition</a></p><div class=grid>'+policy.map(([title,fact,action])=>'<article><h2>'+title+'</h2><p>'+fact+'</p><div class=kicker>Proposed action</div>'+action+'</article>').join('')+'</div>'}
tab('Policy',policies)
const local=location.hostname==='127.0.0.1'&&location.port==='8877'
async function post(route,body){
 const r=await fetch(route,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 if(!r.ok)throw Error('request')
 return r.json()
}
async function loadReports(){
 const box=$('reports')
 if(!box)return
 box.innerHTML='<hr><button id="detailBtn">Show up to 10 reports</button> <a href="'+esc(cityURL())+'">City query</a>'
 $('detailBtn').onclick=async()=>{
  box.textContent='Checking city reports…'
  try{
   const r=await fetch(local?'/reports?'+new URLSearchParams({feed,year,kind,cell:cell?cell.join(','):''}):cityURL())
   if(!r.ok)throw Error()
   const raw=await r.json();const records=local?raw:raw.map(r=>[r.date_occ.slice(0,10),codes[r.c]])
   box.innerHTML='<hr><b>Latest rows · occurrence date</b>'+records.slice(0,10).map(([d,i])=>'<div class=row><span>'+esc(names[i])+'</span><small>'+esc(d)+'</small></div>').join('')+(records.length?'':'No reports returned.')
  }catch(e){box.textContent='City feed unavailable. Snapshot counts are still shown.';if(year===2026&&kind===0&&(!cell||cell.join(',')==='0,0'))box.innerHTML='<hr>Saved Dec 12 sample'+evidence.latest[cell?1:0].map(([d,c])=>'<div class=row>'+names[codes[c]]+'<small>'+d+'</small></div>').join('')}
 }
}
function fallback(q){
 if(/judge|sentenc|repeat|predict|suspect|safest|guilt|arrest|identity/i.test(q))return 'limitations'
 if(/campus|clery|usc/i.test(q))return 'campus'
 if(/recommend|policy|initiative/i.test(q))return 'policy'
 if(/categor|breakdown|leading|most/i.test(q))return 'breakdown'
 if(/count|how many|total|summary/i.test(q))return 'summary'
 return 'unknown'
}
function reply(label){
 const group=selected(rows(year,feed))
 const scope=year+' '+feed+' · '+(cell?'cell '+cell.join(','):'five miles')+' · '+names[kind]
 const facts=names.slice(1).map((name,i)=>[name,sum(group.filter(r=>codes[r[4]]===i+1))]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1])
 const source='<p>Source · LAPD '+feed+' grid, retrieved '+data.asof+'. <a href="#verification">See Verification for queries.</a></p>'
 if(label==='summary')return '<h2>'+scope+'</h2>'+fmt(sum(group))+' reported rows. '+source
 if(label==='breakdown')return '<h2>'+scope+'</h2>'+facts.map(([n,c])=>bar(n,c,sum(group))).join('')+source
 if(label==='campus')return alerts()
 if(label==='policy')return policies()
 if(label==='limitations')return 'These reports do not establish who committed an offense, future safety, judge effects or reconviction. <a href="#policy">See Policy for the evidence needed.</a>'
 return 'I can summarize your map selection, show a category breakdown, retrieve annual campus statistics or explain policy proposals.'
}
async function ask(e){
 e.preventDefault()
 const q=$('question').value,box=$('answer')
 let mode='Local rules',label=fallback(q)
 if(/202[0-9]/.test(q)&&!q.includes(String(year))&&!/campus|clery/i.test(q)){box.innerHTML='Select the requested year on the <a href="#map">map</a> first.' ;return}
 if(local&&label!=='limitations'){
  try{let a=await post('/ask',{q});if(a.intent!=='offline'){mode='Local LLM · intent only';label=a.intent}}catch(err){mode='Model unavailable · local rules'}
 }
 box.innerHTML='<hr><p>'+mode+'</p>'+reply(label)
}
function assistant(){
 return '<article><h2>Ask about this selection</h2><p>'+year+' · '+feed+' · '+names[kind]+' · '+(cell?'cell '+cell.join(', '):'five miles')+'. Change filters on the map. Answers use the current selection.</p><form class=row onsubmit="ask(event)"><input id=question required maxlength=400 aria-label="Question" placeholder="Which categories lead?"><button>Ask</button></form><div id=answer aria-live=polite></div></article>'
}
tab('Ask',assistant)
if(metrics)tab('Tests',()=>'<article><h2>Quality report</h2><p>Local test run · '+metrics.date+'</p>'+metrics.checks.map(([k,n,m])=>bar(k+' · '+n+' / '+m,n,m)).join('')+'<hr>'+metrics.notes.map(t=>'<p>'+esc(t)+'</p>').join('')+'</article>')
function homicideMap(y,f,x=null,z=null){
 navigate('map',()=>{
 kind=5;$('type').value='5';year=y;feed=f;cell=x===null?null:[x,z]
 dx=dy=0;scale=cell?1.5:1
 if(cell){dx=-(x+.5)*54*scale;dy=(z+.5)*54*scale}
 $('streets').checked=true
 })
 $('returnReview').scrollIntoView({block:'start'})
}
function homicideView(){
 const series=[[2023,'Legacy'],[2024,'Legacy'],[2024,'NIBRS'],[2025,'NIBRS'],[2026,'NIBRS']].map(([y,f])=>[y,f,sum(data.grid.filter(r=>r[0]===f&&r[1]===y&&codes[r[4]]===5))])
 const peak=Math.max(...series.map(r=>r[2]))
 const count=s=>homicide.filter(r=>r.status===s).length
 return `<div class="grid" id="hScope"><article><div class="kicker">LAPD · Five miles around USC</div><h2>Homicide reports by year</h2>
 <p>Select a bar to open the map for that year and reporting system.</p>
 ${series.map(([y,f,n])=>`<button onclick="homicideMap(${y},'${f}')">${bar(y+' · '+f+([2024,2026].includes(y)?' · partial':''),n,peak)}</button>`).join('')}
 <p class="note">The 2024 feeds overlap. Do not add them. The 2026 snapshot is incomplete.</p></article>
 <article><div class="kicker">Historical sample · Nov 27 – Dec 29, 2023</div><h2>Where the sources agree</h2>
 <p>We compared ${homicide.length} LAPD rows with nine selected adult entries from the <a href="https://homicide.latimes.com/">LA Times Homicide Report</a>. The archive ends in 2023.</p>
 ${['Strong','Review','Unpaired'].map((s,i)=>bar(['All four checks agree','Needs review','No pair in this sample'][i],count(s),homicide.length)).join('')}
 <p>We compare the date, street, hundred block and age. Each agreement earns one point. Missing information earns none.</p>
 <p>These scores describe evidence, not probabilities. Even four points cannot confirm identity. The newspaper sample is selective. Unpaired rows do not establish omissions.</p>
 <a href="https://github.com/devenpal/Cardinal/blob/main/METHODOLOGY.md#homicide-comparison">Read the method</a></article></div>
 <article><div class="row"><h2>Compare individual records</h2><select id="hFilter" aria-label="Filter homicide comparison" onchange="hList()"><option value="">All records</option><option value="Strong">Strong candidates</option><option value="Review">Needs review</option><option value="Unpaired">Unpaired</option></select></div>
 <p>Newest first. Open a row to inspect the source records or locate the LAPD grid square. The sample stays fixed when map filters change.</p>
 <div id="hRecords">${hRows('',0)}</div></article>`
}
function hList(start=0){$('hRecords').dataset.start=start;$('hRecords').innerHTML=hRows($('hFilter').value,start)}
function hRows(filter,start){
 const list=homicide.filter(r=>!filter||filter===r.status)
 const slice=list.slice(start,start+10)
 return `<div class="row"><b aria-live="polite">${start+1}–${start+slice.length} of ${list.length}</b>${start?'<button onclick="hList(0)">Previous</button>':''}${list.length>start+10?'<button onclick="hList(10)">Next</button>':''}</div>`+
 slice.map(r=>{
 const paired=r.checks&&/^https:\/\/homicide\.latimes\.com\/post\/[a-z0-9-]+\/$/.test(r.url)
 const score=paired?r.checks.filter(Boolean).length+' / 4':'No score'
 const checks=paired?'<ul>'+r.checks.map((ok,i)=>'<li>'+['Occurrence and death date','Street name','Hundred block','Age'][i]+' · '+(ok===null?'Unavailable in one or both records':ok?'Agrees':'Differs')+'</li>').join('')+'</ul>':'<p>No selected article agreed on both date and street. An incident and a death can occur on different days.</p>'
 return `<details><summary>${esc(r.date)} · <b>${esc(r.status)} · ${score}</b></summary>${checks}<div class="row"><a href="https://data.lacity.org/resource/2nrs-mtv8.json?dr_no=${encodeURIComponent(r.dr)}">LAPD record ↗</a>${paired?'<a href="'+esc(r.url)+'">LA Times article ↗</a>':''}<button onclick="homicideMap(2023,'Legacy',${Number(r.x)},${Number(r.y)})">View square</button></div></details>`
 }).join('')
}
if(homicide)tab('Homicides',homicideView)
if(local){
 let b=document.createElement('button');b.id='refresh';b.textContent='Refresh LAPD'
 b.onclick=async()=>{b.disabled=true;b.textContent='Refreshing…';try{await post('/refresh',{});location.reload()}catch(e){b.textContent='Refresh failed · retry';b.disabled=false}}
 $('nav').append(b)
}
initNavigation()
function cityURL(){
 const u=new URL(data.urls[feed==='Legacy'?0:2]),p=u.searchParams
 const [,lat,lon,code]=p.get('$group').split(',')
 let where=p.get('$where')+' AND date_extract_y(date_occ)='+year
 if(kind)where+=' AND '+code+"='"+Object.keys(codes).find(k=>codes[k]===kind&&((feed==='Legacy')===['210','310','510','230','110'].includes(k)))+"'"
 if(cell)where+=' AND '+lat+'='+cell[1]+' AND '+lon+'='+cell[0]
 p.delete('$group');p.set('$select','date_occ,'+code+' as c')
 p.set('$where',where);p.set('$order','date_occ DESC');p.set('$limit','10')
 return u.toString()
}
$('monthly').insertAdjacentHTML('afterend','<details class="card"><summary style="cursor:pointer">How the map is built</summary><p>Center 34.0222, −118.2851. A five-mile circle around University Park uses local miles per degree. The circle clips one-mile squares. Labels are approximate. Color scales to the largest visible count and resets with each filter.</p><p>Offense rows come from <a href="https://data.lacity.org/d/2nrs-mtv8">legacy LAPD</a> and <a href="https://data.lacity.org/d/k7nn-b2ep">NIBRS</a>. Occurrence year can differ from reporting year. The feeds overlap. Choose either system for 2024. Missing coordinates and reports outside the five chosen codes are excluded.</p><p>The category mapping is approximate. The legacy assault and robbery selections omit separate attempted or alternative codes. Do not infer personal risk, emergency status or the effect of a policy from raw counts.</p></details>')
