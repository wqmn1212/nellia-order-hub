import {createRequire} from 'module';const require=createRequire('/usr/lib/node_modules/');const pw=require('playwright');
const D=process.argv[2];const b=await pw.chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+D+'/card/cards.html');await p.evaluate(()=>document.fonts.ready);
for(const i of (process.argv[3]||'c1,c2,c3,c4,c5,c6,story').split(','))await p.locator('#'+i).screenshot({path:`${D}/card/${i}.png`});await b.close();
