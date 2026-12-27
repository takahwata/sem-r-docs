(()=>{
  'use strict';
  if(location.protocol==='file:'){
    document.querySelectorAll('a[href],form[action]').forEach(node=>{
      const attr=node.matches('a')?'href':'action',value=node.getAttribute(attr);
      if(/^(?:\.{1,2}|google-algorithm-updates)\/(?=#|\?|$)/.test(value)) node.setAttribute(attr,value.replace('/','/index.html'));
    });
  }
  if(!document.body.classList.contains('reference'))return;
  const params=new URLSearchParams(location.search);
  const date=params.get('d')||'';
  if(/^\d{4}-\d\d-\d\d$/.test(date))document.querySelector('#d').value=date;
  if(params.has('q'))document.querySelector('#q').value=params.get('q').slice(0,90);
  document.querySelectorAll('.compact select').forEach(menu=>menu.addEventListener('change',()=>{
    if(!menu.value)return;
    let target=document.getElementById(menu.value);
    if(location.hash==='#'+menu.value)target.scrollIntoView();
    else location.hash=menu.value;
    menu.selectedIndex=0;
  }));
  const list=[...document.querySelectorAll('.rail nav a')].map(a=>[a,document.getElementById(a.hash.slice(1))]);
  let pending=false;
  function update(){
    let current=null,year=null;
    for(const [a,el] of list){
      const bounds=el.getBoundingClientRect(),y=Math.min(160,innerHeight*.3);
      if(bounds.top<=y){
        if(el.id.startsWith('year-')){if(bounds.bottom>y)year=a}
        else current=a;
      }
    }
    if(window.scrollY+innerHeight>=document.documentElement.scrollHeight-5)current=list.find(([a])=>a.hash==='#bibliography')[0];
    for(const [a] of list){
      if(a===current||a===year||(!current&&a===list[0][0]))a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
    pending=false;
  }
  function request(){if(!pending){pending=true;requestAnimationFrame(update)}}
  window.addEventListener('scroll',request,{passive:true});
  window.addEventListener('resize',request);
  document.addEventListener('toggle',request,true);
  request();
  // Avoid restoring stale parameters on reload when the visitor edits a transferred search.
  const clear=()=>{
    if(location.search&&location.protocol!=='file:'){
      try{history.replaceState(null,'',location.pathname+location.hash)}catch{}
    }
  };
  for(const name of ['input','change','reset'])document.querySelector('#finder').addEventListener(name,clear);
  document.querySelector('#suggest').addEventListener('click',clear);
})();
