import {createRequire} from 'module';const require=createRequire('/usr/lib/node_modules/');let pw;try{pw=require('playwright')}catch{pw=createRequire(process.cwd()+'/')('playwright')}
import fs from 'fs';const D=process.argv[2];const caps=JSON.parse(fs.readFileSync(D+'/caps.json'));
const b=await pw.chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<style>@font-face{font-family:P;src:url(file:///root/.fonts/Pretendard-Bold.otf)}*{margin:0}body{width:1080px;height:1920px;font-family:Pretendard,P;font-weight:700;background:transparent}
#c{position:absolute;left:0;right:0;bottom:700px;text-align:center;font-size:88px;line-height:1.25;letter-spacing:0;color:#fff;-webkit-text-stroke:13px #241A1E;paint-order:stroke fill;text-shadow:0 6px 18px rgba(36,26,30,.35)}
#c.big{-webkit-text-stroke:26px #A34E68;font-size:220px;bottom:auto;top:560px;text-align:right;right:76px;letter-spacing:.04em;transform:rotate(-6deg)}#c.mid{bottom:760px}#c.top{bottom:auto;top:430px;text-align:right;right:110px;font-size:104px}</style><div id=c></div>`);
for(const c of caps){await p.evaluate(c=>{const e=document.getElementById('c');e.className=c.big?'big':c.mid?'mid':c.top?'top':'';e.innerHTML=c.text},c);await p.screenshot({path:`${D}/${c.id}.png`,omitBackground:true})}
await b.close();
