"""Rebuild the fixed historical comparison from public LAPD rows and selected Times cards."""
import json, math, re, sys
from pathlib import Path
from urllib.parse import urlencode
from sources import CITY, PRESS, download, police, day
from linkage import address

# Adult archive cards selected by location for an illustrative comparison.
# Keep only normalized block information here. The source page supplies the original.
CARDS = [
 ('12-12','Flower Street',27,'jalil-sosai-illera'),
 ('12-10','1500 West 71st Street',32,'christopher-watson'),
 ('12-03','16th St',44,'daniel-michael-morales'),
 ('12-03','8500 South Hoover Street',32,'marquette-deon-scott'),
 ('11-30','West Gage Avenue',41,'obet-jonathan-garcia'),
 ('11-28','800 West Olympic Boulevard',43,'sidney-barrett-morris'),
 ('11-28','1800 Menlo Avenue',29,'spencer-padilla'),
 ('11-27','600 Mateo Street',62,'mark-steven-diggs'),
 ('11-27','900 Alandele Avenue',33,'michael-benjamin-latt')]
QUERY=CITY+'?'+urlencode({'$select':'dr_no,date_occ,location,vict_age,crm_cd,lat,lon',
 '$where':"crm_cd='110' AND date_occ >= '2023-01-01' AND date_occ < '2024-01-01'",'$limit':5000})

def street(s):
    block, road = address(s)
    return block, re.sub(r' (st|av|blvd|bl)$','',re.sub(r'^[nsew] ','',road))

def compare(card,row):
    md,place,age,_=card
    a,x=street(place)
    b,y=street(row['street'])
    return [day('2023-'+md)==row['date'], bool(x and x==y),
            None if a is None or b is None else a==b,
            None if not row['age'] else age==row['age']]

def build(raw):
    if not raw or len(raw)>=5000:raise ValueError('Empty or capped input')
    geo={}
    for r in raw:
        x=(float(r['lon'])+118.2851)*57.25
        y=(float(r['lat'])-34.0222)*69.1
        if x*x+y*y<=25 and '2023-11-27'<=r['date_occ'][:10]<='2023-12-29':
            if r['dr_no'] in geo:raise ValueError('Duplicate DR number')
            geo[r['dr_no']]=(r,math.floor(x),math.floor(y))
    rows,bad=police([v[0] for v in geo.values()])
    if bad:raise ValueError('Check LAPD schema')
    out=[]
    for r in sorted(rows,key=lambda r:(r['date'],r['id']),reverse=True):
        _,x,y=geo[r['id']]
        if not re.fullmatch(r'\d{9}',r['id']):raise ValueError('Unexpected DR format')
        rec=dict(date=r['date'].isoformat(),x=x,y=y,dr=r['id'],status='Unpaired')
        possible=[]
        for card in CARDS:
            checks=compare(card,r)
            if checks[0] and checks[1]:possible.append((checks,card[3]))
        if len(possible)>1:raise ValueError('Ambiguous candidate')
        if possible:
            checks,slug=possible[0]
            rec.update(checks=checks,status='Strong' if all(checks) else 'Review',url=PRESS+'post/'+slug+'/')
        out.append(rec)
    links=[r['url'] for r in out if 'url' in r]
    if len(set(links))!=len(links) or len(links)!=len(CARDS):raise ValueError('Archive alignment changed. Review before replacing snapshot.')
    return out

if __name__=='__main__':
    raw=json.loads(Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else download(QUERY))
    Path('data/homicide.json').write_text(json.dumps(build(raw),indent=2)+'\n')
