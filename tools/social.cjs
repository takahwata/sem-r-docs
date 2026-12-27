// Render 1200 x 630 metadata images in a local browser with Japanese fonts.
// Optional. The tracked PNGs are sufficient for the standard offline build.
const {chromium}=require('playwright');
const path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const root=path.resolve(__dirname,'..');
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 const p=await browser.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
 await p.goto(pathToFileURL(path.resolve(root,'public/index.html')).href);
 await p.addStyleTag({content:[
 '.site-head,.hub,.site-foot,.examples,#quick{display:none!important}',
 '.hero{height:630px;border-bottom:14px solid #0a634e}',
 '.hero-in{width:1060px;position:relative;height:100%;display:flex;padding:0}',
 '.hero-copy{width:62%}.hero-copy .eyebrow{font-size:18px}.art{right:-45px;width:50%}',
 '.hero h1{font-size:54px;line-height:1.48;margin:26px 0}.hero .lead{font-size:21px;line-height:1.8}',
 '.brand{margin-bottom:64px;font-size:25px}.brand b{font-size:20px}'
 ].join('\n')});
 await p.evaluate(()=>{let brand=document.querySelector('.brand');document.querySelector('.hero-copy').prepend(brand);});
 await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:path.resolve(root,'src/library.png')});
 await p.evaluate(()=>{
    document.querySelector('h1').innerHTML='Googleアルゴリズム<br><span>アップデート年表</span>';
    document.querySelector('.eyebrow').textContent='GOOGLE UPDATE HISTORY';
    document.querySelector('.lead').textContent='2017年以降のGoogle検索・Discoverの変更を収録';
 });
 await p.screenshot({path:path.resolve(root,'src/updates.png')});
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
