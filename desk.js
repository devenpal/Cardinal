function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function alerts(){
 return '<div class=grid><article><div class=kicker>Published notices · USC DPS</div><h2>Recent timely warnings</h2><p>Selected notices from the university archive. Check the linked notice for campus and status.</p>'+
 evidence.alerts.map(([d,t,u])=>'<hr><div class=row><a href="'+esc(u)+'">'+esc(t)+' ↗</a><small>'+esc(d)+'</small></div>').join('')+
 '<hr><a href="https://dps.usc.edu/category/alerts/timely-warnings/">All timely warnings</a> · <a href="https://dps.usc.edu/alerts/log/">Current log and 60-day log</a></article>'+
 '<article><div class=kicker>University Park · Clery geography</div><h2>Reported on campus</h2><table><tr><th>Category</th><th>2023</th><th>2024</th><th>2025</th></tr>'+
 evidence.campus.map((r,i)=>'<tr><td>'+names[i+1]+'</td>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+
 '</table><p class=note>USC includes some electric scooters and bikes under motor vehicle theft. The residence hall column is a subset. Never add these counts to LAPD rows.</p><a href="'+evidence.annual+'">2026 annual security report · UPC</a></article></div>'
}
function audit(){
 let table=''
 for(let f of ['Legacy','NIBRS'])for(let y of years){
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
