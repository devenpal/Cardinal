"""Embed a read-only view for previewers which do not execute scripts."""
import math,json
from pathlib import Path

def embed(page):
    data=json.loads(Path('data/campus.json').read_text())
    counts={}
    for feed,year,x,y,c,n,d in data['grid']:
        if year==2026 and feed=='NIBRS':
            counts[x,y]=counts.get((x,y),0)+n
    svg='<svg width="100%" viewBox="0 0 600 600"><defs><clipPath id="disc"><circle cx="300" cy="300" r="270"/></clipPath></defs><g clip-path="url(#disc)">'
    for x in range(-5,5):
        for y in range(-5,5):
            shade=int(5*math.sqrt(counts.get((x,y),0)/max(counts.values())))
            color=['#f6e4bd','#efbf83','#db875c','#b94b46','#81263d','#511529'][shade]
            svg+=f'<rect x="{300+x*54}" y="{246-y*54}" width="54" height="54" fill="{color}" stroke="white"/>'
    svg+='</g><circle cx="300" cy="300" r="38" fill="#34132a"/><text x="300" y="309" text-anchor="middle" font-size="28" fill="white">USC</text></svg>'
    roads=Path('data/base.svg').read_text().replace('id="r','id="preview-r').replace('href="#r','href="#preview-r')
    svg=svg.replace('<defs>',roads+'<defs>').replace('<g clip-path','<g opacity=".38" clip-path')
    block=f"""<article id="snapshot"><a style="display:block;background:#701930;color:white;padding:12px;border-radius:8px;text-align:center" href="https://cardinal-usc.devenpanchal-s.chatgpt.site/">Open interactive map in browser</a>
    <p>Read-only preview · {sum(counts.values()):,} selected LAPD rows in 2026 through {max(r[6] for r in data['grid'])}.</p>{svg}
    <p>Five miles around campus · Darker cells have more reported offenses. Open the link for filters, zoom and reports.</p></article>"""
    return page.replace('<p id=stamp>',block+'<p id=stamp>').replace('<div id=home>','<div id=home hidden>').replace('\ninitNavigation()','\nif($("snapshot"))$("snapshot").hidden=true;\ninitNavigation()')
