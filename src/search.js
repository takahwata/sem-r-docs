(()=>{
  const $=s=>document.querySelector(s), form=$('#quick'), input=$('#term'), options=$('#choices');
  const path=form.getAttribute('action'), all=JSON.parse($('#catalog').textContent);
  const norm=s=>s.normalize('NFKC').trim().toLowerCase().replace(/[\s・_-]/g,'');
  const asDate=s=>{
    let m=s.normalize('NFKC').trim().match(/^(\d{4})[-./年](\d\d?)[-./月](\d\d?)日?$/);
    if(!m)return '';
    let d=m[1]+'-'+m[2].padStart(2,'0')+'-'+m[3].padStart(2,'0');
    return !isNaN(Date.parse(d))&&new Date(d).toISOString().startsWith(d)?d:'';
  };
  function jump(hash,query=''){
    let link=document.createElement('a');
    link.href=path+query+hash;document.body.append(link);link.click();link.remove();
  }
  function search(term){
    let raw=term.trim(), date=asDate(raw), value=norm(raw);
    if(!value){jump('#lookup');return}
    if(/^(20\d\d)年?$/.test(value)&&all.years.includes(parseInt(value))){jump('#year-'+parseInt(value));return}
    if(/^(年表|googleアルゴリズムアップデート年表|アップデート年表)$/.test(value)){jump('#archive');return}
    if(/^(グラフ|年別比較|件数)$/.test(value)){jump('#compare');return}
    if(/^(予告|次回|事前予告|最新状況)$/.test(value)){jump('#latest');return}
    jump('#lookup',date?'?d='+date:'?q='+encodeURIComponent(raw));
  }
  form.onsubmit=e=>{e.preventDefault();search(input.value)};
  form.addEventListener('keydown',ev=>{if(ev.isComposing&&ev.key==='Enter')ev.stopPropagation()});
  let close=()=>{options.hidden=true};
  function recommend(){
    options.replaceChildren();
    let raw=input.value.trim();
    if(!raw){close();return}
    let date=asDate(raw),words=raw.split(/\s+/).map(norm);
    let match=all.rows.filter(r=>date?(r[3]&&r[3]<=date&&date<=r[4]||r[5].includes(date)):words.every(w=>norm(r[2]).includes(w)));
    for(let [id,title] of match.slice(0,4)){
      let a=document.createElement('a');a.href=path+'#'+id;a.textContent=title;options.append(a);
    }
    let go=document.createElement('button');go.type='button';
    go.textContent=date?'この日の展開・公表を調べる →':'年表で「'+raw+'」を検索 →';
    go.onclick=()=>search(raw);options.append(go);
    options.hidden=false;
  }
  input.addEventListener('input',recommend);
  input.addEventListener('focus',recommend);
  form.addEventListener('focusout',()=>setTimeout(()=>{if(!form.contains(document.activeElement))close()},50));
  document.addEventListener('pointerdown',e=>{if(!form.contains(e.target))close()});
  form.addEventListener('keydown',e=>{
    if(e.key==='Escape'){input.focus();close();return}
    if(!['ArrowDown','ArrowUp'].includes(e.key)||e.isComposing)return;
    if(options.hidden)recommend();
    let nodes=[input,...options.children],n=nodes.indexOf(document.activeElement);
    e.preventDefault();nodes[(n+(e.key==='ArrowDown'?1:-1)+nodes.length)%nodes.length].focus();
  });
  document.querySelectorAll('.examples button').forEach(b=>b.onclick=()=>search(b.textContent));
  document.body.classList.add('js');
})();
