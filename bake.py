"""Draw the fixed geographic street layer at 6x resolution."""
from PIL import Image,ImageDraw
from pathlib import Path
import re,base64,io
raw=Path('data/streets.svg').read_text()
paths=re.findall(r' d="(M[^"]+)"',raw)
im=Image.new('RGB',(3600,3600),'#f5f5ef')
pen=ImageDraw.Draw(im)
for i,c,w in [(0,'#d0d4cf',4),(1,'#bcc0bc',15),(1,'white',10),(2,'#acb0aa',8),(3,'#989d99',26),(3,'#ffda86',18)]:
    for p in paths[i].split('M')[1:]:
        xy=[tuple(round(float(v)*6) for v in pt.split(',')) for pt in p.split()]
        pen.line(xy,fill=c,width=w,joint='curve')
im=im.resize((3000,3000),Image.Resampling.LANCZOS).quantize(48)
buf=io.BytesIO()
im.save(buf,'PNG',optimize=True)
Path('data/base.svg').write_text('<image width="600" height="600" pointer-events="none" href="data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()+'"/>')
