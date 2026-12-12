"""Run against a clean Chromium test page opened at the local dashboard via CDP."""
from websockets.sync.client import connect
import json,urllib.request,base64,os,time,statistics
target=json.load(urllib.request.urlopen('http://127.0.0.1:9331/json'))[0]
ws=connect(target['webSocketDebuggerUrl'],max_size=10000000)
def call(method,**params):
    ws.send(json.dumps(dict(id=1,method=method,params=params)))
    while True:
        d=json.loads(ws.recv(timeout=10))
        if d.get('id')==1:
            return d['result']
def js(expr):
    d=call('Runtime.evaluate',expression=expr,returnByValue=True,awaitPromise=True)
    if 'exceptionDetails' in d:raise RuntimeError(str(d)[:550])
    return d['result'].get('value')
def click(sel):
    x,y=js("""(()=>{const n=document.querySelector('%s');n.scrollIntoView({block:'center'});const r=n.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"""%sel)
    for name in ['mousePressed','mouseReleased']:
        call('Input.dispatchMouseEvent',type=name,x=x,y=y,button='left',clickCount=1)
width=int(os.environ.get('WIDTH',1250))
print(width,js("[innerWidth,document.title,document.body.scrollWidth,document.querySelectorAll('.tile').length]"))
assert js('innerWidth>=document.body.scrollWidth && document.querySelectorAll(".tile").length>70')
click('#plus')
assert js('scale===1.5')
click('#minus')
assert js('scale===1')
click('[data-x="1"][data-y="1"]')
assert js('cell.join(",")==="1,1"')
click('#reset')
assert js('cell===null')
click('#years button:nth-child(2)')
assert js('year===2024 && feed==="NIBRS"')
assert js("""$('feed').value='Legacy';$('feed').onchange();sum(rows(year,feed))===13381""")
assert js("""$('type').value='1';$('type').onchange();$('unit').textContent.includes('Robbery')""")
for i in range(2,8):
    click('#nav button:nth-child(%d)'%i)
    assert js('!$("other").hidden && $("other").innerText.length>40 && document.body.scrollWidth<=innerWidth')
click('#nav button:nth-child(6)')
js("""$('question').value='which judge';$('question').form.requestSubmit()""")
assert js("""$('answer').innerText.includes('reconviction')""")
click('#nav button')
assert js('!$("home").hidden')
print('PASS',width, '15 checks')
print('ms',js("(()=>{let t=[];for(let i=0;i<60;i++){let start=performance.now();pick(2023+i%4);void document.body.offsetHeight;t.push(performance.now()-start)}return t.sort((a,b)=>a-b).filter((v,i)=>[29,56].includes(i))})()"))
assert js("""data.urls.every(u=>new URL(u).hostname==='data.lacity.org')&&evidence.alerts.every(a=>new URL(a[2]).hostname==='dps.usc.edu')""")
assert js("""new URL(cityURL()).searchParams.get('$limit')==='10'""")
assert js("""['judge','safest','suspect','predict guilt','repeat offender','sentencing'].every(q=>fallback(q)==='limitations')""")
assert js("""['count','campus','policy','breakdown','unrelated'].map(fallback).join(',')==='summary,campus,policy,breakdown,unknown'""")
assert js("""(async()=>{const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:'how many'})});return (await r.json()).intent==='offline'})()""")
print('Additional checks passed')

assert js("""(()=>{
 const [demo,alerts]=document.querySelectorAll('.actions a')
 const a=demo.getBoundingClientRect(), b=alerts.getBoundingClientRect()
 return a.height>=44 && a.height===b.height && (innerWidth<310 || (a.y===b.y && a.right<b.left))
  && b.right<=innerWidth && demo.href.endsWith('/Cardinal-Demo.mp4')
  && document.querySelector('#stamp').getBoundingClientRect().top>=b.bottom+10
})()""")
print('Demo and alert button layout passed')
