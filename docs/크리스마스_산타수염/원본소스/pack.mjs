import {createRequire} from 'module';const require=createRequire('/usr/lib/node_modules/');const pw=require('playwright');import fs from 'fs';
const D=process.argv[2],N=+process.argv[3],W=4;fs.mkdirSync(D+'/pk',{recursive:true});const b=await pw.chromium.launch();
await Promise.all([...Array(W)].map(async(_,w)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+D+'/card/pack.html');await p.evaluate(()=>document.fonts.ready);await p.waitForFunction(()=>[...document.images].every(i=>i.complete));
for(let i=w;i<N;i+=W){await p.evaluate(t=>draw(t),i/24);await p.screenshot({path:`${D}/pk/${String(i+1).padStart(3,'0')}.jpg`,type:'jpeg',quality:96})}}));await b.close();
