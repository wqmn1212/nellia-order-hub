import re
s=open('src.html').read(); n=0; prev=None; out=[]
# pair gif/still sections with the same name -> same number
def rep(m):
    global n,prev
    nm=re.search(r'data-name="([^"]+)"',m.group(0)).group(1)
    if nm!=prev: n+=1
    k='%02d'%n + ('' if nm!=prev else '1'); prev=nm
    return m.group(0).replace('<section','<section data-id="%s"'%k,1)
s=re.sub(r'<section[^>]*>',rep,s)
s=s.replace('data-f="@a"','data-f="44"').replace('data-f="@b"','data-f="24"').replace('data-f="@c"','data-f="2"')
js='''<script>window.__set=()=>{document.fonts.ready.then(()=>document.querySelectorAll('section').forEach(e=>{const h=e.getBoundingClientRect().height; if(h) e.style.height=Math.ceil(h)+'px'}));document.querySelectorAll('.clip').forEach(c=>{c.style.backgroundImage=`url(clip/${c.dataset.clip}/${String(c.dataset.f).padStart(3,'0')}.png)`;c.style.backgroundPosition=(c.dataset.pos||'50 50').split(' ').map(v=>v+'%').join(' ')});
const Y=[[1,1025],[2,1238],[3,1402]];const k=660/900*900/2081;const f=(y)=>-650+(y*2.5055-105)*660/2081;[['1',1015],['2',1235],['3',1395]].forEach(([i,y])=>{const t=f(y);document.getElementById('l'+i).style.top=t+'px';document.getElementById('c'+i).style.top=(t-22)+'px'})}</script>'''
open('page.html','w').write('<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><link rel="stylesheet" href="page.css"><body>'+s+js+'</body></html>'); print(n)
