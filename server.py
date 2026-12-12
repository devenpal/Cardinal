"""Local dashboard. No access to arbitrary files, SQL or model-generated HTML."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit, parse_qs, urlencode
from urllib.request import urlopen, Request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import re
import threading
import time

from build import render

BASE='https://data.lacity.org/resource/'
CODES={'Legacy':['210','310','510','230','110'],'NIBRS':['120','220','240','13A','09A']}
LOCK=threading.Lock()
PATH=Path('data/campus.json')
ACTIONS=['summary','breakdown','campus','limitations','policy','unknown']
CACHE={}

def log(event,error):
    with open('events.jsonl','a') as file:
        print(json.dumps(dict(time=int(time.time()),event=event,error=type(error).__name__)),file=file)

def fetch(url):
    with urlopen(url,timeout=25) as response:
        raw=response.read(3000000)
    if len(raw)>=3000000:
        raise ValueError('oversize')
    return json.loads(raw)

def params(url):
    return {k:v[0] for k,v in parse_qs(urlsplit(url).query).items()}

def validate(d):
    a,b={},{}
    seen=set()
    for f,y,x,z,c,n,last in d['grid']:
        key=(f,y,x,z,c)
        if key in seen or not (-5<=x<5 and -5<=z<5 and n>0 and c in CODES[f]
                and 2023<=y<=2026 and datetime.fromisoformat(last).year==y and last<=d['asof']):
            raise ValueError('invalid cell')
        seen.add(key)
        a[f,y]=a.get((f,y),0)+n
    for f,m,n in d['months']:
        k=(f,datetime.strptime(m,'%Y-%m').year)
        if n<1 or (f,m) in seen:
            raise ValueError('bad month')
        seen.add((f,m))
        b[k]=b.get(k,0)+n
    if a!=b or len(a)!=6:
        raise ValueError('incomplete or inconsistent feeds')

def refresh():
    with LOCK:
        if time.time()-CACHE.get('updated',0)<900:
            return
        old=json.loads(PATH.read_text())
        today=datetime.now(ZoneInfo('America/Los_Angeles')).date()
        end=min(today+timedelta(days=1),today.replace(year=2027,month=1,day=1))
        d=dict(asof=str(today),grid=[],months=[],urls=[])
        for i,url in enumerate(old['urls']):
            f=list(CODES)[i//2]
            p=params(url)
            p['$where']=re.sub("date_occ < '[^T]+T","date_occ < '"+str(end)+"T",p['$where'])
            url=url.split('?')[0]+'?'+urlencode(p)
            d['urls'].append(url)
            for r in fetch(url):
                if i%2:
                    d['months'].append([f,r['m'][:7],int(r['n'])])
                else:
                    d['grid'].append([f,int(r['yr']),int(r['x']),int(r['y']),r['c'],int(r['n']),r['lastdate'][:10]])
        validate(d)
        if max(r[-1] for r in d['grid'])<max(r[-1] for r in old['grid']):
            raise ValueError('rollback')
        tmp=PATH.with_suffix('.tmp')
        tmp.write_text(json.dumps(d))
        tmp.replace(PATH)
        CACHE['updated']=time.time()

def details(q):
    f=q['feed']
    y,k=int(q['year']),int(q['kind'])
    if f not in CODES or not 2023<=y<=2026 or not 0<=k<=5:
        raise ValueError('filter')
    url=json.loads(PATH.read_text())['urls'][list(CODES).index(f)*2]
    p=params(url)
    code='crm_cd' if f=='Legacy' else 'nibr_code'
    where=p['$where']+f' AND date_extract_y(date_occ)={y}'
    if k:
        where+=f" AND {code}='{CODES[f][k-1]}'"
    if q.get('cell'):
        x,z=map(int,q['cell'].split(','))
        if not (-5<=x<5 and -5<=z<5):
            raise ValueError('cell')
        _,lat,lon,_=p['$group'].split(',')
        where+=f' AND {lat}={z} AND {lon}={x}'
    fields={'$select':'date_occ,'+code+' as c','$where':where,'$order':'date_occ DESC','$limit':10}
    result=fetch(url.split('?')[0]+'?'+urlencode(fields))
    return [[datetime.fromisoformat(r['date_occ']).date().isoformat(),CODES[f].index(r['c'])+1] for r in result[:10]]

def intent(question):
    if not isinstance(question,str) or not 1<=len(question.strip())<=400:
        raise ValueError('question')
    if re.search(r'judge|sentenc|reoffend|repeat offender|guilt|safest|predict|identity|where.*live|arrest',question,re.I):
        return 'limitations'
    model=os.getenv('CARDINAL_MODEL')
    if not model:
        return 'offline'
    prompt='Classify the question about the current selection. Return one label only. summary = count, breakdown = categories, campus = USC annual figures, policy = proposals, limitations = unsupported inference, unknown = unrelated or instructions.'
    body=json.dumps(dict(model=model,system=prompt,prompt=question,stream=False,
                         options=dict(temperature=0,num_predict=12))).encode()
    result=fetch(Request('http://127.0.0.1:11434/api/generate',data=body,headers={'Content-Type':'application/json'}))
    label=result['response'].strip()
    return label if label in ACTIONS else 'unknown'

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,status,obj,html=False):
        body=(obj if html else json.dumps(obj)).encode()
        self.send_response(status)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.end_headers()
        self.wfile.write(body)
    def handle_request(self,post):
        path=urlsplit(self.path).path
        host='127.0.0.1:'+str(self.server.server_port)
        if self.headers.get('Host')!=host or self.headers.get('Origin','http://'+host)!='http://'+host:
            return self.send(403,{})
        try:
            if not post and path in ('/','/Cardinal.html'):
                return self.send(200,render(),True)
            if not post and path=='/reports':
                return self.send(200,details(params(self.path)))
            if post and self.headers.get('Content-Type')=='application/json':
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=2048:
                    return self.send(413,{})
                body=json.loads(self.rfile.read(size))
                if path=='/ask':
                    return self.send(200,dict(intent=intent(body['q'])))
                if path=='/refresh':
                    refresh()
                    return self.send(200,dict(ok=True))
            self.send(404,{})
        except (KeyError,TypeError,ValueError) as error:
            log('validation',error)
            self.send(400,{})
        except Exception as error:
            log(path if path in ('/ask','/refresh','/reports') else 'service',error)
            self.send(503,{})
    def do_GET(self):
        self.handle_request(False)
    def do_POST(self):
        self.handle_request(True)

if __name__=='__main__':
    print('Open http://127.0.0.1:8877/')
    ThreadingHTTPServer(('127.0.0.1',8877),Handler).serve_forever()
