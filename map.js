const $=id=>document.getElementById(id)
const names=['All five categories','Robbery','Burglary','Motor vehicle theft','Aggravated assault','Homicide']
const codes={'210':1,'310':2,'510':3,'230':4,'110':5,'120':1,'220':2,'240':3,'13A':4,'09A':5}
let year=2026,cell=null,scale=1,dx=0,dy=0,kind=0,drag=null
const fmt=n=>n.toLocaleString('en-US')
const years=[2023,2024,2025,2026]
const system=y=>y===2023?'Legacy':'NIBRS'
let feed=system(year)
const tiles=$('scene')
$('type').innerHTML=names.map((n,i)=>'<option value="'+i+'">'+n+'</option>').join('')
$('type').onchange=()=>{kind=+$('type').value;draw()}
$('feed').onchange=()=>{feed=$('feed').value;draw()}
const inside=(x,y)=>!cell||(x===cell[0]&&y===cell[1])
function rows(y,f){return data.grid.filter(r=>r[0]===f&&r[1]===y&&(!kind||codes[r[4]]===kind))}
const sum=a=>a.reduce((s,r)=>s+r[5],0)
const selected=a=>a.filter(r=>inside(r[2],r[3]))
function bar(label,n,max){
 return '<div class=row><span>'+label+'</span><b>'+fmt(n)+'</b></div><div class=bar><i style="width:'+100*n/Math.max(1,max)+'%"></i></div>'
}
function streets(){
 if(!$('streets').checked)return ''
 const z=scale>1.8?14:13,n=2**z,cx=(180-118.2851)/360*n,cy=(1-Math.asinh(Math.tan(34.0222*Math.PI/180))/Math.PI)*n/2
 const size=24901*Math.cos(34.0222*Math.PI/180)/n*54
 let s=''
 for(let i=Math.floor(cx-300/size);i<cx+300/size;i++)
 for(let j=Math.floor(cy-300/size);j<cy+300/size;j++)
 s+='<image x="'+(300+(i-cx)*size)+'" y="'+(300+(j-cy)*size)+'" width="'+(size+.1)+'" height="'+(size+.1)+'" href="https://tile.openstreetmap.org/'+z+'/'+i+'/'+j+'.png"/>'
 return s
}
function transform(){
 dx=Math.max(-300*(scale-1),Math.min(300*(scale-1),dx))
 dy=Math.max(-300*(scale-1),Math.min(300*(scale-1),dy))
 tiles.setAttribute('viewBox',[(300-300/scale-dx/scale),(300-300/scale-dy/scale),600/scale,600/scale].join(' '))
}
function draw(){
 const all=rows(year,feed),a=selected(all),counts={}
 for(const r of all){let k=r[2]+','+r[3];counts[k]=(counts[k]||0)+r[5]}
 const compact=scale<1.5
 const peak=Math.max(1,...Object.values(counts))
 $('stamp').textContent='Snapshot '+data.asof+'  /  Latest selected-feed occurrence '+data.grid.filter(r=>r[0]===feed&&r[1]===year).map(r=>r[6]).sort().pop()+' · Publication may lag.'
 $('feed').innerHTML=(year===2024?['Legacy','NIBRS']:[system(year)]).map(f=>'<option '+(f===feed?'selected':'')+'>'+f+'</option>').join('')
 $('where').textContent=cell?'Cell '+cell.join(', ')+' · relative to USC':'University Park Campus'
 $('period').textContent=year+' / '+feed+' · '+(cell?'Selected cell':'Five-mile radius')
 $('total').textContent=fmt(sum(a))
 $('unit').textContent=names[kind]+' · reported offense rows'
 $('years').innerHTML=years.map(y=>'<button class="'+(year===y?'active':'')+'" onclick="pick('+y+')">'+y+(y===2024||y===2026?'*':'')+'<b>'+fmt(sum(selected(rows(y,y===year?feed:system(y)))))+'</b></button>').join('')
 $('warning').textContent='2023 uses legacy records. 2024* shows one partial feed at a time. 2025 and 2026* use NIBRS. 2026 is incomplete. Avoid direct comparisons across the transition.'
 $('breakdown').innerHTML=names.map((v,i)=>i&&(!kind||kind===i)?bar(v,sum(a.filter(r=>codes[r[4]]===i)),sum(a)):'').join('')
 $('recent').innerHTML='<h2>Latest occurrence by category</h2>'+ (a.length?[...new Set(a.sort((r,s)=>s[6].localeCompare(r[6])).map(r=>codes[r[4]]))].map(i=>'<div class=row>'+names[i]+'<small>'+a.find(r=>codes[r[4]]===i)[6]+'</small></div>').join(''):'No matching rows')+'<div id="reports"></div>'
 let s='<defs><clipPath id="radius"><circle cx="300" cy="300" r="270"/></clipPath></defs>'+streets()+'<g clip-path="url(#radius)">'
 for(let x=-5;x<5;x++)for(let y=-5;y<5;y++){
  if(Math.hypot(Math.abs(x+.5)-.5,Math.abs(y+.5)-.5)>=5)continue
  let n=counts[x+','+y]||0,t=Math.sqrt(n/peak),color=['#f6e4bd','#efbf83','#db875c','#b94b46','#81263d','#511529'][Math.floor(5*t)]
  let left=300+x*54,top=246-y*54,tx=left+27,ty=top+27
  const d=Math.hypot(tx-300,ty-300)
  if(d>248){tx=300+(tx-300)*248/d;ty=300+(ty-300)*248/d}
  s+='<g class="tile" tabindex="0" role="button" aria-label="Cell '+x+','+y+' · '+n+' rows" data-x="'+x+'" data-y="'+y+'"><rect x="'+left+'" y="'+top+'" width="54" height="54" fill="'+color+'" fill-opacity="'+($('streets').checked?.50:.95)+'" stroke="'+(cell&&inside(x,y)?'#111':'#fff')+'" stroke-width="'+(cell&&inside(x,y)?4:1)+'"/><text pointer-events="none" x="'+tx+'" y="'+(ty+5)+'" text-anchor="middle" font-size="14" font-weight="bold" fill="'+(t>=.6&&!$('streets').checked?'white':'#331423')+'">'+(compact||d>268?'':n)+'</text></g>'
 }
 const places=[[-1.7,2.7,'Koreatown'],[2.2,2.1,'Downtown'],[-3.1,-.1,'West Adams'],[.5,-2.7,'South LA']]
 const labels=compact&&!$('streets').checked?places.map(([x,y,t])=>'<text class="landmark" text-anchor="middle" x="'+(300+x*54)+'" y="'+(300-y*54)+'">'+t+'</text>').join(''):''
 tiles.innerHTML=s+labels+'</g><circle cx="300" cy="300" r="270" stroke="#732440" stroke-width="1.5" fill="none" pointer-events="none"/><g pointer-events="none"><rect x="278" y="289" width="44" height="22" rx="10" fill="#241928"/><text x="300" y="305" text-anchor="middle" fill="#ffd380" font-size="14" font-weight="bold">USC</text></g>'
 transform()
 $('legend').innerHTML='0 <span style="display:inline-block;width:64px;height:9px;background:linear-gradient(90deg,#f6e4bd,#b94b46,#511529)"></span> '+peak+' rows'
 $('monthly').innerHTML='<h2>Monthly context · full radius, all five categories</h2><p>'+feed+' · '+year+' · months without data omitted</p>'
 let months=data.months.filter(r=>r[0]===feed&&r[1].startsWith(String(year))).sort()
 $('monthly').innerHTML+=months.map(r=>bar(r[1],r[2],Math.max(...months.map(m=>m[2])))).join('')
 $('unit').innerHTML+=' · <a href="'+data.urls[feed==='Legacy'?0:2]+'">Source data</a>'
 $('tip').textContent=cell?fmt(sum(a))+' rows · '+year+' · Details below':compact?'Tap for totals · Zoom for counts':'Select a cell · Drag to pan'
 if(typeof loadReports==='function')loadReports()
}
function pick(y){year=y;feed=system(y);draw()}
function zoom(f){let v=Math.min(5,Math.max(1,scale*f));dx*=v/scale;dy*=v/scale;scale=v;draw()}
$('plus').onclick=()=>zoom(1.5)
$('minus').onclick=()=>zoom(1/1.5)
$('reset').onclick=$('clear').onclick=()=>{scale=1;dx=dy=0;cell=null;draw()}
$('streets').onchange=draw
tiles.onpointerdown=e=>{drag=[e.clientX,e.clientY,dx,dy,e.target.closest('.tile')];tiles.setPointerCapture(e.pointerId)}
tiles.onpointermove=e=>{if(drag){dx=drag[2]+(e.clientX-drag[0])*600/tiles.clientWidth;dy=drag[3]+(e.clientY-drag[1])*600/tiles.clientWidth;transform()}}
function choose(el){if(el){cell=[+el.dataset.x,+el.dataset.y];draw()}}
tiles.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<6)choose(drag[4]);drag=null}
tiles.onpointercancel=()=>drag=null
tiles.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(e.target.closest('.tile'))}}
function tab(label,fn){
 let b=document.createElement('button');b.textContent=label
 b.onclick=()=>{for(let t of $('nav').children)t.className='';b.className='active';$('home').hidden=!!fn;$('other').hidden=!fn;if(fn)$('other').innerHTML=fn();else draw()}
 $('nav').append(b);return b
}
window.addEventListener('resize',draw)
const mapTab=tab('Map')
