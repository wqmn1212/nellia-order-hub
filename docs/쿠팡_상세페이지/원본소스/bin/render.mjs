import {createRequire} from 'module'; const require=createRequire(import.meta.url);
const {chromium}=require('playwright'); import fs from 'fs';
const [,, mode='gif', only='', dsf='2']=process.argv; const out=`${process.env.OUT||'out'}/${mode}`; fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(); const ids0=[...fs.readFileSync('page.html','utf8').matchAll(/<section[^>]*data-id="(\d+)"/g)].map(m=>m[1]);
const ids=ids0.filter(i=>!only||only.split(',').includes(i)); const meta={}; const K=4;
await Promise.all([...Array(K).keys()].map(async w=>{
 const p=await b.newPage({viewport:{width:860,height:1200},deviceScaleFactor:+dsf}); await p.goto('file://'+process.cwd()+'/page.html'); 
 await p.evaluate(m=>{document.body.className='mode-'+m; window.__set()},mode); await p.evaluate(()=>document.fonts.ready); await p.waitForLoadState('networkidle'); await p.waitForTimeout(150);
 for(let i=w;i<ids.length;i+=K){const id=ids[i]; const s=p.locator(`section[data-id="${id}"]`); const h=await s.evaluate(e=>{const r=e.getBoundingClientRect(); if(!r.height)return 0;
   const ox=[...e.querySelectorAll('*')].filter(x=>{const q=x.getBoundingClientRect(); return q.width&&!x.closest('.ph,.clip,.free')&&(q.right>r.right+1||q.left<r.left-1)}).map(x=>x.tagName+'.'+x.className+':'+(x.textContent||'').slice(0,20)); if(ox.length)console.log(ox); return {h:r.height,name:e.dataset.name,ov:ox}});
  if(!h) continue; if(h.ov.length) console.log(id,'OVERFLOW',h.ov.join(' | '));
  const isGif=mode==='gif'&&await s.evaluate(e=>e.dataset.gif!==undefined); meta[id]={h:h.h,name:h.name,gif:isGif};
  if(isGif){ meta[id].clips=await s.evaluate(e=>{const r=e.getBoundingClientRect(); return [...e.querySelectorAll('.clip')].filter(c=>c.getBoundingClientRect().height).map(c=>{const q=c.getBoundingClientRect(),g=getComputedStyle(c); return {n:c.dataset.clip,x:Math.round(q.left-r.left),y:Math.round(q.top-r.top),w:Math.round(q.width),h:Math.round(q.height),rad:parseFloat(g.borderTopLeftRadius),pos:c.dataset.pos||'50 50'}})});
   await p.addStyleTag({content:'#x{}'}); 
   await p.evaluate(()=>document.body.classList.add('noov')); await s.screenshot({path:`${out}/${id}_base.png`}); await p.evaluate(()=>{document.body.classList.remove('noov');document.body.classList.add('onlyov')}); await s.screenshot({path:`${out}/${id}_ov.png`,omitBackground:true}); await p.evaluate(()=>document.body.classList.remove('onlyov')); }
  await s.screenshot({path:`${out}/${id}.png`}); }
 await p.close(); }));
await b.close(); fs.writeFileSync(`${out}/meta${only?'_part':''}.json`,JSON.stringify(meta,null,1)); console.log(Object.entries(meta).sort().map(([k,v])=>`${k} ${v.name} ${Math.round(v.h)}${v.gif?' GIF':''}`).join('\n')); console.log('total',Object.values(meta).reduce((a,v)=>a+v.h,0));
