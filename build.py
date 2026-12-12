from fallback import embed
from pathlib import Path
import json

def render():
    def read(path):
        return Path(path).read_text(encoding='utf8')
    page = read('page.html').replace('@roads@',read('data/base.svg')).replace('@labels@',read('data/labels.json'))
    for name in ('campus','evidence','policy','metrics','homicide'):
        p=Path(f'data/{name}.json')
        obj=json.loads(read(p)) if p.exists() else None
        page=page.replace('@'+name+'@', json.dumps(obj,separators=(',',':')).replace('<','\\u003c'))
    return page.replace('@code@',read('navigation.js')+'\n'+read('map.js')+'\n'+(read('desk.js') if Path('desk.js').exists() else ''))

if __name__=='__main__':
    Path('Cardinal.html').write_text(embed(render()),encoding='utf8')
