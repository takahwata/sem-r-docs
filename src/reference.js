(()=>{
'use strict';
const DATA=JSON.parse(document.getElementById('records').textContent);
const {events,extra,labels,years,asof,alerts,pre,embed,minDate}=DATA;
const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>(s||'').normalize('NFKC').toLowerCase().replace(/[\s・_-]+/g,'');
const md=d=>Number(d.slice(5,7))+'月'+Number(d.slice(8))+'日';
const jp=d=>d.slice(0,4)+'年'+md(d);
const span=r=>r.cat===6?r.y+'年 '+r.display:r.e?jp(r.s)+(r.s===r.e?'':'〜'+r.finish):jp(r.s)+'開始・'+r.finish;
const knownEnd=r=>r.e||(r.mark==='展開中'?asof:r.s);
const hasDay=(r,d)=>Boolean(r.s&&r.s<=d&&d<=knownEnd(r));
const hitsYear=(r,y)=>r.s<=y+'-12-31'&&knownEnd(r)>=y+'-01-01';
const getSeries=(sel,yr,timed)=>events.filter(r=>sel[r.cat]&&(timed?hitsYear(r,yr):r.y===yr));
const counts=rr=>labels.map((_,c)=>rr.filter(r=>r.cat===c).length);
const byid=new Map([...events,...extra,...pre].map(x=>[x.id,x]));
const corpus=[...events,...extra].sort((a,b)=>(b.ref||b.s).localeCompare(a.ref||a.s));
const match=(r,q,k)=>{
 if(k!==''&&String(r.cat===7?r.category:r.cat)!==k)return false;
 const txt=norm([r.title,r.alias,r.en,r.key,r.y,r.s,r.short,r.cat===6?r.y+'年'+r.title:'',r.cat===7?'予告 事前予告 次回の予告 '+(r.plan||''):''].join(' '));
 return q.trim().split(/[\s　]+/).every(token=>txt.includes(norm(token)));
};
function lookup(q,d,k){
 const rows=corpus.filter(r=>match(r,q,k));
 const main=rows.filter(r=>r.cat!==6&&(!d||hasDay(r,d)));
 const other=rows.filter(r=>r.cat===6&&(!d||hasDay(r,d)));
 const announcements=[];
 if(d)for(const r of rows){
   if(r.confirmed===d)announcements.push([r,'担当者による完了確認日']);
   if(r.id==='U20231004'&&d==='2023-10-20')announcements.push([r,'公式本文の完了日（終了日時欄は19日）']);
 }
 if(d){
   rows.filter(r=>r.cat===6&&!hasDay(r,d)&&(r.ref===d||r.pub===d||r.preDate===d||r.published===d)).forEach(r=>announcements.push([r,rolesAt(r,d)||(r.ref===d?r.label:'公表・予告日')]));
   for(const [id,dt,what] of alerts){
     if(dt!==d)continue;
     const r=byid.get(id);
     if(!r||!match(r,q,k)||hasDay(r,d)||announcements.some(([z])=>z.id===id))continue;
     announcements.push([r,r.cat===7?jp(r.ref)+'に予告':what]);
   }
 }
 const reported=d?rows.filter(r=>r.reportStart&&r.reportStart<=d&&d<=r.reportEnd):[];
 return {main,other,announcements,reported};
}
function showEntry(r,remark=''){
 const text=esc(r.title+(r.alias?'（'+r.alias+'）':''));
 const date=esc(r.cat===7?(remark?'':jp(r.ref)+'に予告'):span(r));
 const extraText=remark?'<em> '+esc(remark)+'</em>':'';
 if(!embed)return '<div class="hit"><a href="#'+r.id+'">'+text+'</a><span>'+date+extraText+'</span></div>';
 const ref=r.link?'<a href="'+esc(r.link)+'" target="_blank" rel="noopener">'+esc(r.credit)+'</a>':'';
 return '<div class="hit"><details><summary>'+text+'　<span>'+date+extraText+'</span></summary><p>'+esc([r.note,r.scope,r.when,r.span].filter(Boolean).join('　'))+'</p>'+ref+'</details></div>';
}
function group(label,list,news=false){
 if(!list.length)return '';
 return '<p class="bucket">'+esc(label)+'　'+list.length+'件</p>'+list.map(r=>news?showEntry(r[0],r[1]):showEntry(r)).join('');
}
const q=$('#q'),d=$('#d'),kind=$('#kind'),role=$('#role'),output=$('#results'),status=$('#state');
let showAll=false;
const dateRoles={preDate:'予告日',s:'展開開始日',published:'開始公表日',e:'展開完了日'};
const rolesAt=(r,d)=>Object.keys(dateRoles).filter(f=>r[f]===d).map(f=>dateRoles[f]).join('・');
function search(){
 const query=q.value.trim(),date=d.value,k=kind.value,field=role.value;
 output.hidden=!(query||date||k||field||d.validity.badInput);
 if(output.hidden){status.textContent='';output.innerHTML='';return}
 if(!d.validity.valid){status.textContent=jp(minDate)+'から'+jp(asof)+'までの日付を指定してください。';output.innerHTML='';return}
 const {main,other,announcements,reported}=lookup(query,date,k);
 const announced=!date&&(query||k)?pre.filter(r=>match(r,query,k)):[];
 const n=main.length+other.length,cap=showAll?99999:8;
 let block='';
 if(field){
   const found=[...pre,...corpus].filter(r=>match(r,query,k)&&r[field]&&(!date||date===r[field])).sort((a,b)=>b[field].localeCompare(a[field]));
   const label=dateRoles[field];
   status.textContent=(date?jp(date)+'が':'')+label+(date?'の記録':'が分かる記録')+'　'+found.length+'件';
   block=found.slice(0,cap).map(r=>showEntry(r,label+' '+jp(r[field])+(r.cat===7?'（予告のみ）':r.cat===6?'（その他の変更）':''))).join('');
   if(!found.length)block='<p>この条件に該当する記録はありません。</p>';
   if(found.length>cap)block+='<button type="button" class="expandList">該当する全件を表示</button>';
 }else if(date){
   status.textContent=jp(date)+'　展開・実施日の記録 '+n+'件';
   const byDate=list=>list.map(r=>[r,[r.s<date&&date!==r.e?'展開中':'',rolesAt(r,date)].filter(Boolean).join('・')]);
   block=group('主要6分類',byDate(main),true)+group('その他の変更',byDate(other),true)+group('同日の公表・予告など（実施件数の対象外）',announcements,true)+group('当時の報道で示された期間（実施件数の対象外）',reported.map(r=>[r,'報道による実施期間 '+md(r.reportStart)+'〜'+md(r.reportEnd)]),true);
   if(!n)block='<p>指定の条件で展開日を特定できる記録はありません。</p>'+block;
   block+='<p class="fine">開始日と完了日を含む日単位の照合。完了日が不明な過去の変更は開始日のみ表示。公表日は実施日と区別しています。</p>';
 }else{
   status.textContent='該当する記録　'+n+'件';
   block=group('予告（集計外）',announced)+group('主要6分類',main.slice(0,cap))+group('その他の変更',other.slice(0,cap));
   if(!n&&announced.length)status.textContent='今後の予告';
   if(!n&&!announced.length){
      if(['予告','事前予告','次回','次回の予告'].includes(norm(query)) && (k===''||k==='0') && !pre.some(r=>k===''||r.category===0)){
        status.textContent='次回のアップデート予告';
        block='<p>'+esc(jp(asof)+'の確認時点で、次回の'+(k==='0'?'コア':'')+'アップデートの予告はありません。')+'</p>';
      }else block='<p>別の名称や通称、種類でお試しください。</p>';
   }
   if(main.length>cap||other.length>cap)block+='<button type="button" class="expandList">該当する全件を表示</button>';
 }
 output.innerHTML=block;
 const more=$('.expandList');
 if(more)more.onclick=()=>{showAll=true;search()};
}
const toggles=all('.legend input'),tabs=all('.view button'),graph=$('#chart'),tip=$('#hint'),focus=$('#focusYear');
let timed=false,picked=0;
const position=(s,y,end=false)=>{
 const [yr,mo,day]=s.split('-').map(Number);
 if(yr<y)return 0;if(yr>y)return 100;
 return (mo-1+(day-1+Number(end))/new Date(Date.UTC(y,mo,0)).getUTCDate())*100/12;
};
function segments(list,y){
 const lanes=[];
 const parts=list.map(r=>{
   const a=position(r.s,y),b=position(knownEnd(r),y,true);
   let j=lanes.findIndex(last=>last<=a);
   if(j<0)j=lanes.length;lanes[j]=b;
   return {a,b,j,r};
 });
 const html=parts.map(({a,b,j,r})=>{
    const point=!r.e&&r.mark!=='展開中',vert=12*(j-(lanes.length-1)/2)-(point?4:5);
    return '<span aria-hidden="true" data-event="'+r.id+'" class="band c'+r.cat+(point?' point':'')+'" style="left:'+a+'%;top:calc(50% + '+vert+'px);'+(point?'':'width:'+(b-a)+'%')+'"></span>';
 }).join('');
 const marker=d.value&&d.validity.valid&&d.value.startsWith(String(y))?'<span class="dayline" style="left:'+position(d.value,y)+'%"></span>':'';
 return [html+marker,Math.max(32,lanes.length*12+7)];
}
const ceil=Math.max(2,Math.ceil(Math.max(...years.map(y=>events.filter(r=>r.y===y).length))/2)*2);
const rangeTitle=(rows)=>counts(rows).map((n,c)=>n?labels[c]+' '+n+'件':'').filter(Boolean).join('、')||'該当なし';
function paint(){
 const on=toggles.map(x=>x.checked);
 const ticks=timed?Array.from({length:12},(_,i)=>i+1):Array.from({length:ceil/2+1},(_,i)=>i*2);
 tabs.forEach((t,i)=>t.setAttribute('aria-pressed',String(i===Number(timed))));
 $('#toggleAll').textContent=on.every(Boolean)?'すべて解除':'すべて表示';
 const cls=timed?'plotrow cal':'plotrow';
 const axis='<div class="'+cls+' axis" aria-hidden="true"><span class="year">年</span><span class="ruler">'+ticks.map(n=>'<span>'+n+(timed&&n===1?'月':'')+'</span>').join('')+'</span>'+(timed?'':'<span class="right">計</span>')+'</div>';
 const byYear=years.map(y=>{
   const list=getSeries(on,y,timed);
   const bars=counts(list).map((n,i)=>n?'<span class="segment c'+i+'" style="width:'+n/ceil*100+'%">'+n+'</span>':'').join('');
   const [plot,size]=timed?segments(list,y):[bars,32];
   const alt=y+'年　'+rangeTitle(list)+'。選択して一覧を表示';
   return '<button type="button" class="'+cls+'" data-y="'+y+'" aria-label="'+esc(alt)+'" aria-pressed="'+(picked===y)+'"><span class="year">'+y+'</span><span class="graph" style="--grid:'+200/ceil+'%;min-height:'+size+'px">'+plot+'</span>'+(timed?'':'<b class="right">'+list.length+'</b>')+'</button>';
 }).join('');
 graph.innerHTML=axis+byYear;
 tip.hidden=true;
 $('#explain').textContent=on.every(v=>!v)?'表示する分類を選択してください。':timed?'帯は展開期間、丸は開始日のみ。前年からの続きも表示。2018年8月はGoogleが実施を公表した日に丸を付けました。':'開始年に1件ずつ集計。年を選ぶと内訳と日付を確認できます。';
 focus.hidden=!picked;
 if(picked){
    const list=getSeries(on,picked,timed);
    let head='<div class="pickhead"><strong>'+picked+'年'+(timed?'に展開':'に開始')+'　'+list.length+'件</strong>'+(embed?'':'<a href="#year-'+picked+'">年表へ移動 ↓</a>')+'<button type="button" id="closeYear">閉じる</button></div>';
    focus.innerHTML=head+list.map(r=>showEntry(r,r.y<picked?'前年から継続':'')).join('');
    $('#closeYear').onclick=()=>{const y=picked;picked=0;paint();$('[data-y="'+y+'"]').focus()};
 }
}
graph.addEventListener('click',e=>{
 const row=e.target.closest('[data-y]');if(!row)return;
 const y=Number(row.dataset.y);
 picked=picked===y?0:y;paint();$('[data-y="'+y+'"]').focus({preventScroll:true});
 if(picked&&focus.getBoundingClientRect().top>window.innerHeight-60)focus.scrollIntoView({block:'nearest'});
});
graph.addEventListener('pointermove',e=>{
 const r=e.target.closest('[data-y]');if(!r||e.pointerType==='touch'){tip.hidden=true;return}
 const y=Number(r.dataset.y);const a=byid.get(e.target.dataset.event);
 const list=getSeries(toggles.map(t=>t.checked),y,timed);
 tip.textContent=a?a.title+'　'+span(a):y+'年　'+rangeTitle(list);
 const b=$('.plotbox').getBoundingClientRect();
 tip.hidden=false;
 tip.style.left=Math.max(0,Math.min(b.width-tip.offsetWidth-1,e.clientX-b.left+12))+'px';
 tip.style.top=Math.max(0,e.clientY-b.top-tip.offsetHeight-12)+'px';
});
graph.addEventListener('pointerleave',()=>{tip.hidden=true});
tabs.forEach((t,i)=>t.onclick=()=>{timed=i===1;paint()});
toggles.forEach(t=>t.onchange=paint);
$('#toggleAll').onclick=()=>{const next=!toggles.every(t=>t.checked);toggles.forEach(t=>t.checked=next);paint()};
function run(){showAll=false;search();if(timed)paint()}
q.oninput=run;d.oninput=run;d.onchange=run;kind.onchange=run;role.onchange=run;
$('#finder').onsubmit=e=>{e.preventDefault();run()};
$('#finder').onreset=()=>setTimeout(()=>{run();q.focus()},0);
all('#suggest button').forEach(t=>t.onclick=()=>{
 const v=t.dataset.fill,dt=/^\d{4}-/.test(v);
 d.value=dt?v:'';q.value=dt?'':v;kind.value='';role.value='';run();
});
function reveal(hash){
 const el=document.getElementById(hash.slice(1));if(!el)return;
 let a=el;
 while(a){if(a.tagName==='DETAILS')a.open=true;a=a.parentElement}
 el.scrollIntoView({block:'start'});
}
if(!embed){
 window.addEventListener('hashchange',()=>reveal(location.hash));
 document.addEventListener('click',ev=>{
   const a=ev.target.closest('a[href^="#"]');
   if(a){const hash=a.getAttribute('href');if(hash===location.hash)reveal(hash)}
 });
}
paint();search();document.body.classList.add('js');
if(!embed&&location.hash)requestAnimationFrame(()=>reveal(location.hash));
})();
