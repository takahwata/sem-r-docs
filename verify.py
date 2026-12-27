"""Checks for the public, two-page site. No downloads or third-party packages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import argparse, json, xml.etree.ElementTree as ET
from build import ROOT, PUBLISH, SLUG, V, D, EVENTS, TABLE, YEARS, ASOF, load

class SitePage(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.refs=[]
        self.ct=0
        self.ld=[]
        self.canonical=None
        self.noindex=False
        self.read=None
        self.opened=[]
        self.records={}
        self.html=(path/'index.html').read_text(encoding='utf-8')
        self.feed(self.html)
        self.close()

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):
            assert a['id'] not in self.ids, ('Duplicate ID',a['id'])
            self.ids.add(a['id'])
        if tag=='h1': self.ct+=1
        if tag=='a':
            self.links.append(a['href'])
            if a.get('target')=='_blank': assert 'noopener' in a.get('rel','')
        if tag=='script':
            assert 'src' not in a
            self.read=a.get('type')
            self.name=a.get('id')
        if tag=='link' and a.get('rel')=='canonical': self.canonical=a['href']
        if tag=='meta' and a.get('name')=='robots': self.noindex='noindex' in a['content']
        if tag=='meta' and a.get('property')=='og:image': self.image=a['content']

    def handle_data(self,s):
        if self.read=='application/json':self.records[self.name]=json.loads(s)
        if self.read=='application/ld+json':self.ld.append(json.loads(s))
    def handle_endtag(self,tag):
        if tag=='script': self.read=None

def verify(path,base):
    pages={base+route:SitePage(path/route) for route in ('',SLUG)}
    ids=pages[base+SLUG].ids
    expected={'index.html',SLUG+'index.html','sitemap.xml','robots.txt','library.png','updates.png'}
    present={f.relative_to(path).as_posix() for f in path.rglob('*') if f.is_file()}
    assert present==expected,(present^expected)
    assert {n.text for n in ET.parse(path/'sitemap.xml').findall('.//{*}loc')}==set(pages)
    assert base+'sitemap.xml' in (path/'robots.txt').read_text(encoding='utf-8')
    ga4=load('ga4.js')
    assert f"var ALLOWED_HOST = '{urlsplit(PUBLISH).hostname}';" in ga4
    assert "var GA4_ID = 'G-VYJ959SB64';" in ga4
    copies=int(base==PUBLISH)
    for url,page in pages.items():
        head=page.html.partition('</head>')[0]
        assert head.count('<script>\n'+ga4+'\n</script>')==copies,url
        for marker in ('G-VYJ959SB64','googletagmanager.com/','client_probe'):
            assert page.html.count(marker)==copies,(url,marker)
        assert page.ct==1 and page.canonical==url and len(page.ld)==1
        assert page.noindex==(base!=PUBLISH)
        assert page.image.startswith(base)
        file=path/page.image[len(base):]
        assert file.read_bytes()[16:24]==bytes.fromhex('000004b000000276')
        for href in page.links:
            target=urlsplit(urljoin(url,href))
            assert target.scheme=='https',href
            if target.netloc!=urlsplit(base).netloc: continue
            dest=target._replace(fragment='',query='').geturl()
            assert dest in pages,(url,href,dest)
            if target.fragment: assert target.fragment in pages[dest].ids,(url,href)
    all_rows=EVENTS+D['extra']+D['pre']
    keys={x['id'] for x in all_rows}
    assert len(all_rows)==len(keys)
    assert keys<=ids and all('year-'+str(y) in ids for y in YEARS)
    assert sum(n for _,n in TABLE)==len(EVENTS)
    assert all(not x.get('s') and not x.get('e') for x in D['pre'])
    assert pages[base+SLUG].records['records']==D
    assert {r[0] for r in pages[base].records['catalog']['rows']}==keys
    if ASOF=='2026-12-27':
        assert [len(EVENTS),len(D['extra']),len(D['pre'])]==[59,23,1]
        # Preserve historical fragment links and keep approximate dates out of day searches.
        assert {s for s in ids if s.startswith('src-')}=={f'src-{i:03d}' for i in range(1,194)}
        extra={x['id']:x for x in D['extra']}
        for rid,announced in [('R20180924','2018-09-24'),('R20180927','2018-09-29'),
                              ('R20190801','2019-08-01'),('R20231115','2023-11-15'),
                              ('R20240731','2024-07-31')]:
            row=extra[rid]
            assert row['pub']==announced and not row['s'] and not row['e'],rid
        assert extra['R20231115']['preDate']=='2023-05-10'
        assert sum(x['cat']==0 for x in EVENTS)==29
        assert [n for y,n in TABLE]==[3,3,3,10,10,9,7,4,10]
        update=next(i for i in EVENTS if i['id']=='U20261202')
        assert [update[k] for k in ('preDate','s','published','e')]==['2026-11-24','2026-12-02','2026-12-16','2026-12-18']
    print(f'OK {base} / {len(keys)} records, {len(ids)} IDs and {sum(len(p.links) for p in pages.values())} links checked.')

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('path',type=Path,nargs='?',default=ROOT/'public')
    args.add_argument('--base-url',default=PUBLISH)
    a=args.parse_args()
    verify(a.path,a.base_url.rstrip('/')+'/')
