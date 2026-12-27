"""Package the two generated views into one independent review copy. Never deployed."""
from pathlib import Path
import sys
from build import ROOT, SLUG, load, home_page, reference_page, PUBLISH

switch = r"""
(()=>{
 const home=document.querySelector('#library-panel');
 const reader=document.querySelector('#updates-panel');
 const nav=document.querySelectorAll('.mainnav a:not(.outlink)');
 const back=document.querySelector('.to-top[href="#top"]')?.closest('footer')?.querySelector('a.to-top');
 const landing=document.title;
 function view(){
   const id=location.hash.slice(1),article=id&&!['library','top','main'].includes(id);
   home.hidden=!!article;reader.hidden=!article;
   document.getElementById('homeStyle').media=article?'not all':'all';
   document.getElementById('readerStyle').media=article?'all':'not all';
   document.body.className=(article?'reference':'home')+' js';
   document.querySelector('.skip').setAttribute('href',article?'#reading':'#main');
   if(back)back.setAttribute('href',article?'#updates':'#top');
   document.title=article?'Googleアルゴリズムアップデート年表 | SEMリサーチ 資料室':landing;
   nav.forEach((a,i)=>{if(i===Number(!!article))a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
   if(['library','updates','top',''].includes(id))window.scrollTo(0,0);
   if(article)window.dispatchEvent(new Event('resize'));
 }
 function move(to){
   if(location.hash===to){view();document.getElementById(to.slice(1))?.scrollIntoView()}
   else location.hash=to;
 }
 document.addEventListener('click',e=>{
   const a=e.target.closest('a');if(!a)return;
   const value=a.getAttribute('href')||'';
   if(value==='./'||value==='../'||value==='./index.html'||value==='../index.html'){
      e.preventDefault();move('#library');return;
   }
   if(!value.startsWith('google-algorithm-updates/'))return;
   e.preventDefault();
   const url=new URL(value,'https://docs.sem-r.com/');
   document.querySelector('#choices').hidden=true;
   const query=document.querySelector('#q'),day=document.querySelector('#d');
   query.value=url.searchParams.get('q')||'';day.value=url.searchParams.get('d')||'';
   document.querySelector('#kind').value='';document.querySelector('#role').value='';
   query.dispatchEvent(new Event('input',{bubbles:true}));
   move(url.hash||'#updates');
 });
 addEventListener('hashchange',view);
 view();
})();
"""

def package():
    top=home_page(PUBLISH,preview=True)
    ref=reference_page(PUBLISH,preview=True)
    doc=top.split('<style>')[0].replace('<link rel="canonical"','<meta name="robots" content="noindex,nofollow"><link rel="canonical"')
    style=lambda text:text.split('<style>',1)[1].split('</style>',1)[0]
    doc+='<style id="homeStyle">'+style(top)+'</style>\n<style id="readerStyle">'+style(ref)+'</style></head>'
    doc+=top.split('</head>')[1].split('<main')[0].replace('class="home"','class="reference"')
    def body(text):
        return text[text.index('<main'):text.index('<footer')]
    doc+='<div id="library-panel">'+body(top)+'</div><div id="updates-panel"><div id="updates"></div>'
    doc+=body(ref).replace('id="main"','id="reading"')+'</div>'
    doc+=top[top.index('<footer'):top.index('</footer>')+len('</footer>')]
    doc+='\n<script>\n'+load('navigation.js')+'\n'+load('search.js')+'\n'+switch+'\n'+load('reference.js')+'</script>\n</body></html>\n'
    return doc

if __name__=='__main__':
    Path(sys.argv[1]).write_text(package(),encoding='utf-8',newline='\n')
