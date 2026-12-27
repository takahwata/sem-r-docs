"""Import a reviewed, self-contained SEM Research v2 HTML file. No raw CSV or notes required.
This optional editorial tool uses Beautiful Soup. Site build and deployment use only Python.
"""
from pathlib import Path
import sys, json
from bs4 import BeautifulSoup

src=Path(__file__).resolve().parent/'src'
doc=BeautifulSoup(Path(sys.argv[1]).read_text(encoding='utf-8'),'html.parser')
data=json.loads(doc.find(id='records').string)
assert not data['embed'] and len(data['labels'])==6
sections=['.intro','#latest','#lookup','#compare','#archive','#kinds','#rules','#bibliography']
assert not doc.select('iframe,object,embed,script[src]')
def html(selector):
    block=doc.select_one(selector)
    assert block and not block.select('script,style')
    return str(block)
payload={'data':data, 'sections':{s[1:]:html(s) for s in sections},
         'checked':doc.select_one('.newshead span').get_text(strip=True),
         'zone':doc.select_one('header p.fine').get_text(strip=True),
         'years':[int(a.text) for a in doc.select('.index a')]}
(src/'reference.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Keep the view logic isolated from each subsequent data import.
if '--init' in sys.argv:
    assert not (src/'reference.js').exists()
    js=doc.find_all('script')[-1].string.strip()
    css=doc.style.string
    main=css[css.index('.index,.jump,.sources'):css.index('footer{margin-top:36px')]
    media=css[css.index('@media(max-width:765px){\n #finder'):css.index('@media print{')]
    (src/'tables.css').write_text('/* Reference v2. Chart and record layout. */\n'+main+media,encoding='utf-8')
    (src/'reference.js').write_text(js+'\n',encoding='utf-8')
print(f"Imported {data['asof']}: {len(data['events'])} + {len(data['extra'])}, {len(data['pre'])} scheduled.")
