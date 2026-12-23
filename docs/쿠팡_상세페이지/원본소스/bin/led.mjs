import {createRequire} from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright'); import fs from 'fs';
fs.rmSync('clip/led',{recursive:true,force:true}); fs.mkdirSync('clip/led',{recursive:true}); const b=await chromium.launch();
// 4 stages x 11 frames: 0-2 button press (previous light fades), 3.. new colour held
await Promise.all([0,1,2,3].map(async st=>{const p=await b.newPage({viewport:{width:772,height:900},deviceScaleFactor:2}); await p.goto('file://'+process.cwd()+'/bin/led.html'); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(200);
 for(let k=0;k<11;k++){ await p.evaluate(([st,k])=>{const pv=(st+3)%4; if(k<2) set(pv,1,k*.18); else set(st,k===2?.75:1,k<5?.36+.21*(k-2):-1)},[st,k]); await p.screenshot({path:`clip/led/${String(st*11+k).padStart(3,'0')}.png`}) } await p.close()})); // 카드용 정지 컷 4장
{const p=await b.newPage({viewport:{width:772,height:900},deviceScaleFactor:3}); await p.goto('file://'+process.cwd()+'/bin/led.html'); await p.evaluate(()=>document.fonts.ready); await p.addStyleTag({content:'#rows{display:none}'}); await p.waitForTimeout(200);
 for(let i=0;i<4;i++){await p.evaluate(i=>set(i,1,-1),i); await p.screenshot({path:`img/led_c${i}.png`,clip:{x:76,y:256,width:340,height:364}})}}
await b.close();
