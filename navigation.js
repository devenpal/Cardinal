// Store selection and position in this history entry. Keep typed questions in memory only.
const sections=new Map(), drafts=new Map()
let activeSection='', entry=0, serial=0, fromReview=false
const route=()=>location.hash.slice(1).toLowerCase()
function remember(){
 if(!activeSection)return
 const state={section:activeSection,entry,fromReview,year,feed,cell,scale,dx,dy,kind,overlay:$('streets').checked,
   scroll:scrollY,method:!!document.querySelector('#home details[open]')}
 if(activeSection==='homicides'){
  state.filter=$('hFilter').value
  state.start=Number($('hRecords').dataset.start||0)
  state.open=[...document.querySelectorAll('#hRecords details')].map(d=>d.open)
 }
 if(activeSection==='ask')drafts.set(entry,[$('question').value,$('answer').innerHTML])
 if(activeSection==='map' && $('reports')?.querySelector('.row'))drafts.set(entry,$('reports').innerHTML)
 else if(activeSection==='map')drafts.delete(entry)
 history.replaceState(state,'')
}
function renderSection(key){
 const {button,fn}=sections.get(key)
 for(const item of sections.values()){
  item.button.classList.toggle('active',item.button===button)
  item.button.removeAttribute('aria-current')
 }
 button.setAttribute('aria-current','page')
 activeSection=key
 $('home').hidden=!!fn;$('other').hidden=!fn
 $('returnReview').hidden=key!=='map'||!fromReview
 if(fn){
  $('other').innerHTML=fn()
  $('stamp').textContent='Snapshot '+data.asof+' · '+({homicides:'Annual LAPD totals and a fixed 2023 comparison','usc-alerts':'Selected notices and annual campus statistics',verification:'Source checks',policy:'Proposals for evaluation',ask:'Answers use your map selection',tests:'Local evaluation results'}[key]||'')
 }else{
  $('other').replaceChildren()
  $('type').value=String(kind)
  draw()
 }
}
function navigate(key,configure){
 if(activeSection===key&&!configure)return
 remember()
 fromReview=activeSection==='homicides' && key==='map' && !!configure
 if(configure)configure()
 entry=++serial
 history.pushState(null,'','#'+key)
 renderSection(key)
 if(scrollY>$('nav').offsetTop)$('nav').scrollIntoView()
 remember()
}
function restore(){
 const s=history.state
 const key=sections.has(route())?route():'map'
 const saved=s?.section===key
 entry=saved?s.entry:++serial
 serial=Math.max(serial,entry)
 fromReview=saved&&s.fromReview
 if(saved){
  year=s.year;feed=s.feed;cell=s.cell;scale=s.scale;dx=s.dx;dy=s.dy;kind=s.kind
  $('streets').checked=s.overlay
 }
 renderSection(key)
 if(saved){
  const draft=drafts.get(entry)
  if(key==='homicides'){
   $('hFilter').value=s.filter;hList(s.start)
   document.querySelectorAll('#hRecords details').forEach((d,i)=>d.open=!!s.open[i])
  }
  if(key==='ask'&&draft){$('question').value=draft[0];$('answer').innerHTML=draft[1]}
  if(key==='map'){
   document.querySelector('#home details').open=s.method
   if(draft)$('reports').innerHTML=draft
  }
  window.scrollTo(0,s.scroll)
 }
 remember()
}
function initNavigation(){
 const nav=$('nav')
 for(const key of ['map','usc-alerts','homicides','verification','policy','ask','tests']){
  if(sections.has(key))nav.append(sections.get(key).button)
 }
 if($('refresh'))nav.append($('refresh'))
 $('returnReview').onclick=()=>history.back()
 if('scrollRestoration' in history)history.scrollRestoration='manual'
 window.addEventListener('popstate',restore)
 window.addEventListener('pagehide',remember)
 document.addEventListener('click',e=>{
  const a=e.target.closest('a[href]')
  if(a&&a.hash&&a.getAttribute("href").startsWith("#")&&sections.has(a.hash.slice(1))){e.preventDefault();navigate(a.hash.slice(1));return}
  if(a&&a.protocol==='https:'){
   remember()
   a.target='_blank';a.rel='noopener noreferrer'
  }
 },true)
 restore()
}
