import {createRequire} from 'module';const require=createRequire('/usr/lib/node_modules/');let pw;try{pw=require('playwright')}catch{pw=createRequire(process.cwd()+'/')('playwright')}
import fs from 'fs';const D=process.argv[2],dur=+process.argv[3],one=process.argv[4];fs.mkdirSync(D+'/f',{recursive:true});
const b=await pw.chromium.launch();const n=Math.round(dur*24);const work=one?[+one]:null;
const run=async(k,K)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+D+'/pack.html');await p.evaluate(()=>document.fonts.ready);await p.waitForLoadState('networkidle');await p.waitForFunction(()=>window.ready);
 if(work){await p.evaluate(t=>seek(t),work[0]);await p.screenshot({path:D+'/one.png'});return}
 for(let i=k;i<n;i+=K){await p.evaluate(t=>seek(t),i/24);await p.screenshot({path:`${D}/f/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}};
await Promise.all(work?[run(0,1)]:[0,1,2,3].map(k=>run(k,4)));await b.close();
