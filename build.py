"""Build a two-page static site, usable at /, at a repository subpath or offline."""
from __future__ import annotations
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
PUBLISH = 'https://docs.sem-r.com/'
SLUG = 'google-algorithm-updates/'
SITE = 'SEMリサーチ 資料室'
TITLE = 'Googleアルゴリズムアップデート年表'
MAIN = 'https://www.sem-r.com/'
COLORS = ['#2a78d6','#eb6834','#6250d6','#1baf7a','#eda100','#e87ba4']

def load(name):
    return (SRC / name).read_text(encoding='utf-8').strip()

def dump(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def jp(d,year=True):
    t=date.fromisoformat(d)
    return (f'{t.year}年' if year else '')+f'{t.month}月{t.day}日'

V = json.loads(load('reference.json'))
D = V['data']
ASOF = D['asof']
S = V['sections']
YEARS = V['years']
EVENTS = D['events']
GROUPS = {y:[i for i in EVENTS if i['y']==y] for y in D['years']}
TABLE = [(y,len(items)) for y,items in GROUPS.items()]
SHORT = date.fromisoformat(ASOF).strftime('%Y.%m.%d')
ICONS = {
    'search':'<circle cx="10.5" cy="10.5" r="6.8"/><path d="m16 16 5 5"/>',
    'arrow':'<path d="M3 12h17m-6-6 6 6-6 6"/>',
    'up':'<path d="M12 21V3m-7 7 7-7 7 7"/>',
    'chev':'<path d="m9 5 7 7-7 7"/>',
    'out':'<path d="M14 4h6v6M20 4 10 14M10 5H4v15h15v-6"/>',
    'date':'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4m8-4v4"/>',
    'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
    'book':'<path d="M12 6C8 3 5 4 2 4v15q6-1 10 1 4-2 10-1V4c-4 0-6-1-10 2v14"/>',
    'list':'<path d="M8 5h12M8 12h12M8 19h12M3 5h.6M3 12h.6M3 19h.6"/>',
    'chart':'<path d="M3 3v18h18M8 16v-4m5 4V6m5 10V9"/>',
    'pulse':'<path d="M2 12h5l3-9 4 18 3-9h5"/>',
    'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7v.3"/>',
    'layers':'<path d="m2 7 10-5 10 5-10 5-10-5ZM2 12l10 5 10-5M2 17l10 5 10-5"/>',
    'bell':'<path d="M5 10a7 7 0 0 1 14 0v4l2 3H3l2-3v-4ZM10 20q2 2 4 0"/>',
    'check':'<path d="m5 12 5 5L20 7"/>'
}
def icon(k):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" class="ico i-{k}" aria-hidden="true">{ICONS[k]}</svg>'

BRAND = '''<svg xmlns="http://www.w3.org/2000/svg" class="brandmark" viewBox="0 0 42 40" fill="currentColor" aria-hidden="true">
<path fill="#0a634e" d="M2 6h7v27H2zM12 2h8v31h-8z"/><path fill="#3d9877" d="m22 8 7-2 8 25-7 2z"/>
<path stroke="#fff" stroke-width="1.6" d="M3.6 12h3.8m6.3 14h4.6m7.1-12 4.2-1.4"/>
<path fill="#084d3d" d="M0 35.5h40v3H0Z"/></svg>'''
def brand(href):
    return f'<a class="brand" href="{href}" aria-label="SEMリサーチ 資料室 トップ">{BRAND}<span>SEMリサーチ</span><b>資料室</b></a>'

def shell(body,article,base,*,preview=False):
    root='../' if article else './'
    ref='./' if article else SLUG
    mainpage='' if article else ' aria-current="page"'
    subpage=' aria-current="page"' if article else ''
    destination=base+(SLUG if article else '')
    page_title=(TITLE+f'（{min(YEARS)}年〜） | '+SITE) if article else SITE+' | 検索とSEOの年表・データ'
    description=(f'{min(YEARS)}年以降のGoogle検索・Discoverの変更を名称や日付で検索。コア、スパムなどの予告日・展開開始日・開始公表日・展開完了日と出典、年別件数、展開期間を掲載。'
                 if article else 'SEMリサーチが運営する検索とSEOの資料室。Google検索やDiscoverの変化を公式発表に基づく年表とグラフで確認できます。')
    schema={'@context':'https://schema.org','@graph':[
        {'@type':'WebSite','@id':base+'#website','name':SITE,'url':base,'inLanguage':'ja','publisher':{'@type':'Organization','name':'SEMリサーチ','url':MAIN}},
        {'@type':'WebPage' if article else 'CollectionPage','@id':destination+'#webpage','name':TITLE if article else SITE,
         'url':destination,'inLanguage':'ja','description':description,'isPartOf':{'@id':base+'#website'}}
    ]}
    if article:
        schema['@graph'].append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':SITE,'item':base},
            {'@type':'ListItem','position':2,'name':TITLE,'item':destination}]})
    else:
        schema['@graph'][1]['hasPart']=[{'@type':'WebPage','name':TITLE,'url':base+SLUG}]
    color=''.join(f'.c{i}{{--c:{v}}}' for i,v in enumerate(COLORS))
    style=load('common.css')+'\n'+((load('tables.css')+'\n'+color+'\n'+load('reference.css')) if article else load('home.css'))
    script=load('navigation.js')+'\n'+(load('reference.js') if article else load('search.js'))
    robots='' if base==PUBLISH else '<meta name="robots" content="noindex,follow">'
    analytics='<script>\n'+load('ga4.js')+'\n</script>\n' if base==PUBLISH and not preview else ''
    social=base+('updates.png' if article else 'library.png')
    return f'''<!doctype html>
<html lang="ja" data-theme="light"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="strict-origin-when-cross-origin">
{analytics}<title>{page_title}</title><meta name="description" content="{description}">
<link rel="canonical" href="{destination}">{robots}
<meta name="theme-color" content="#f1f7f3"><link rel="icon" href="data:image/svg+xml,{encoded_mark()}">
<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:locale" content="ja_JP">
<meta property="og:site_name" content="{SITE}"><meta property="og:title" content="{page_title}">
<meta property="og:description" content="{description}"><meta property="og:url" content="{destination}">
<meta property="og:image" content="{social}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{page_title}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{dump(schema)}</script>
<style>{style}</style>
</head><body id="top" class="{'reference' if article else 'home'}">
<a class="skip" href="#main">本文へ移動</a>
<header class="site-head"><div class="wrap head-in">{brand(root)}
<nav class="mainnav" aria-label="サイト内の移動">
<a href="{root}"{mainpage}>資料室トップ</a>
<a href="{ref}"{subpage}>Googleアップデート年表</a>
<a class="outlink" href="{MAIN}" target="_blank" rel="noopener">SEMリサーチ{icon('out')}</a>
</nav></div></header>
{body}
<footer class="site-foot"><div class="wrap"><div class="footline">{brand(root)}
<a class="to-top" href="#top">ページの先頭へ{icon('up')}</a></div>
<div class="legal"><span lang="en">© SEM Research</span>
<a href="https://www.sem-r.com/privacy">利用者情報の外部送信について</a>
<a class="outlink" href="{MAIN}" target="_blank" rel="noopener">SEMリサーチへ{icon('out')}</a></div></div></footer>
<script>{script}</script>
</body></html>
'''

def encoded_mark():
    from urllib.parse import quote
    return quote(BRAND,safe='')

def figure():
    step=156/len(TABLE)
    bars=''.join(f'<rect x="{5+i*step:.2f}" y="{96-66*n/max(t[1] for t in TABLE):.1f}" width="{step*.65:.1f}" height="{66*n/max(t[1] for t in TABLE):.1f}" fill="{"#ce9a38" if i==len(TABLE)-1 else "#267a60"}"/>' for i,(_,n) in enumerate(TABLE))
    return load('books.svg').replace('%%bars%%',bars)

def chart():
    top=max(n for _,n in TABLE)
    bars=[]
    for i,(y,n) in enumerate(TABLE):
        label=str(y) if len(TABLE)<=10 else '’'+str(y)[-2:]
        bars.append(f'<a href="{SLUG}#year-{y}" title="{y}年の年表（{n}件）" aria-label="{y}年の年表、主要6分類{n}件"><span class="stem" style="--pct:{100*n/top:.2f}%"><b>{n}</b></span><small>{label}</small></a>')
    return f'''<figure class="spark"><figcaption><a href="{SLUG}#compare">年別のアップデート件数{icon("chev")}</a><small>主要6分類・件</small></figcaption>
<div class="columns">{''.join(bars)}</div>
<p>出所　Googleの公表資料・担当者の説明</p></figure>'''

def news():
    def item(label,cls,msg,detail,anchor):
        return f'<li><a href="{SLUG}#{anchor}"><span class="tag {cls}">{label}</span><strong>{esc(msg)}</strong><span class="detail-date">{esc(detail)}</span>{icon("chev")}</a></li>'
    entries=[item('予告','next',r['title'],r['planLabel'],r['id']) for r in D['pre']]
    if not entries:
        entries.append(item('予告','none','次回の予告はありません','','next-update'))
    active=[r for r in EVENTS if r['mark']=='展開中']
    for r in active:
        entries.append(item('展開中','progress',r['title'],jp(r['s'])+'開始',r['id']))
    if not active:
        entries.append(item('展開中','none','展開中と公表されたものはありません','','active'))
    last=max([r for r in EVENTS if r['e']],key=lambda r:r['e'])
    entries.append(item('完了','done',last['title'],jp(last['s'])+'〜'+jp(last['e'],last['s'][:4]!=last['e'][:4]),last['id']))
    return ''.join(entries)

def catalog():
    arr=[]
    for r in D['pre']+sorted(EVENTS+D['extra'],key=lambda r:r.get('s') or r.get('ref',''),reverse=True):
        label=(str(r['y'])+'年 ' if r['cat']==6 else ('予告　' if r['cat']==7 else ''))+r['title']
        keywords=[str(r.get(t,'')) for t in ('en','alias','key','short','plan','s')]
        labels=[r[t] for t in ('published','preDate','pub','ref') if r.get(t)]
        arr.append([r['id'],label,' '.join([label]+keywords),r.get('s'),r.get('e') or (ASOF if r.get('mark')=='展開中' else r.get('s')),labels])
    return dump({'years':YEARS,'rows':arr})

def home_page(base,*,preview=False):
    return shell(f'''<main id="main">
<section class="hero">
<div class="wrap hero-in">
<div class="hero-copy"><p class="eyebrow" lang="en">SEM RESEARCH LIBRARY</p>
<h1>SEMリサーチ<wbr> <span>資料室</span></h1>
<p class="lead">検索の変化を、公式発表とデータからたどる。<br>SEOの実務に役立つ年表や統計をまとめています。</p>
<form id="quick" class="withjs" role="search" action="{SLUG}" method="get">
{icon('search')}<input id="term" name="q" type="search" aria-label="アップデート名や日付で年表を検索" aria-controls="choices" maxlength="90" placeholder="アップデート名や日付で検索" autocomplete="off">
<button type="submit">検索</button><div id="choices" role="group" aria-label="検索候補" hidden></div>
</form>
<div class="examples withjs"><span>検索例</span><button>コアアップデート</button><button>2024年3月</button><button>BERT</button></div>
<noscript><a class="cta" href="{SLUG}#archive">年表を開く {icon('arrow')}</a></noscript></div>
<div class="art">{figure()}</div>
</div></section>
<div class="wrap hub"><section aria-labelledby="library-heading"><h2 id="library-heading" class="hub-heading">{icon("book")}収録資料</h2>
<article class="feature"><div class="feature-copy"><div class="filing"><span>年表</span><time datetime="{min(YEARS)}">{min(YEARS)}年〜</time><small>{icon('clock')} {SHORT} 更新</small></div>
<h3><a href="{SLUG}">Googleアルゴリズム<wbr>アップデート年表</a></h3>
<p>Google検索とDiscoverの主な変更を収録。次回の予告や、順位が変動した日に展開中だったアップデートを調べられます。</p>
<div class="actions"><a class="cta" href="{SLUG}">年表を開く {icon('arrow')}</a>
<a href="{SLUG}#lookup">{icon('search')}名称・日付で探す</a>
<a href="{SLUG}#compare">{icon('chart')}年別に比較</a></div></div>
{chart()}</article></section>
<section class="bulletin" aria-labelledby="news-heading"><div class="bulletin-top"><h2 class="hub-heading" id="news-heading">{icon('pulse')}Googleアップデートの最新状況</h2>
<small>最終確認　{jp(ASOF)}（日本時間）</small></div>
<ul>{news()}</ul><p>日付は原則として米国時間です。<a href="{SLUG}#notice-guide">日付の見方{icon("chev")}</a></p>
</section></div></main><script type="application/json" id="catalog">{catalog()}</script>''',False,base,preview=preview)

NAV=[('latest','最新状況','pulse'),('lookup','名称・日付で検索','search'),('compare','年別グラフ','chart'),('archive','年別の記録','date'),('kinds','6種類の違い','layers'),('rules','日付・集計の見方','info'),('bibliography','参考資料','book')]
def reference_page(base,*,preview=False):
    years=''.join(f'<a href="#year-{y}">{y}</a>' for y in YEARS)
    links=''.join(f'<a href="#{key}" class="nav-{key}">{icon(ic)}{label}</a>' for key,label,ic in NAV)
    select=''.join(f'<option value="{k}">{v}</option>' for k,v,_ in NAV)
    year_select=''.join(f'<option value="year-{y}">{y}年</option>' for y in YEARS)
    return shell(f'''<main id="main">
<div class="wrap"><nav class="crumbs" aria-label="パンくず"><a href="../">資料室トップ</a>{icon('chev')}<span>{TITLE}</span></nav>
<header class="page-info">
<div class="filing"><span>年表</span><time datetime="{min(YEARS)}">{min(YEARS)}年〜</time><small>{icon('clock')} {SHORT} 更新</small></div>
<h1>Googleアルゴリズム<wbr>アップデート年表</h1>
<p>Google検索とDiscoverの変更を、公式発表をもとに整理しました。名称や日付で検索し、各項目から出典を確認できます。</p>
<p class="fine">{V['zone']}</p>
{S['intro']}</header></div>
<nav class="compact withjs" aria-label="目次と年別索引"><div class="wrap"><label>{icon('list')}<select aria-label="目次"><option value="">目次</option>{select}</select></label>
<label>{icon('date')}<select aria-label="年別索引"><option value="">年を選択</option>{year_select}</select></label></div></nav>
<div class="wrap contents">
<aside class="rail">
<nav aria-label="目次"><h2>このページの内容</h2>{links}</nav>
<nav aria-label="年別索引"><h2>年別索引</h2><div class="years">{years}</div></nav>
<a href="#top" class="to-top">{icon('up')}ページの先頭へ</a></aside>
<div class="article">
{S['latest']}
<noscript>検索とグラフにはJavaScriptが必要です。年別集計表と各年の記録はこのまま読めます。</noscript>
{S['lookup']}
{S['compare']}
{S['archive']}
{S['kinds']}
{S['rules']}
{S['bibliography']}
</div></div></main>
<script type="application/json" id="records">{dump(D)}</script>''',True,base,preview=preview)

def build(target,host):
    import shutil
    base=host.rstrip('/')+'/'
    assert urlsplit(base).scheme=='https' and urlsplit(base).netloc in ('docs.sem-r.com','takahwata.github.io')
    (target/SLUG).mkdir(parents=True,exist_ok=True)
    write=lambda name,data:(target/name).write_text(data,encoding='utf-8',newline='\n')
    write('index.html',home_page(base))
    write(SLUG+'index.html',reference_page(base))
    # The repository preview and its production domain have different origins/paths.
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
          ''.join(f'  <url><loc>{base+p}</loc></url>\n' for p in ('',SLUG))+'</urlset>\n')
    for image in ('library.png','updates.png'):
        if (SRC/image).is_file():
            shutil.copyfile(SRC/image, target/image)
    print('Built',target,base)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=ROOT/'public')
    cli.add_argument('--base-url',default=PUBLISH)
    args=cli.parse_args()
    build(args.out,args.base_url)
