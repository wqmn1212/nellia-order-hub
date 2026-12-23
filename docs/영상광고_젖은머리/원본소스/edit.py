"""edit.py <root> <timeline.json> <out.mp4>  장면 이어붙이기 + 자막 + 음악 + 효과음"""
import sys,json,subprocess as sp
R,TL,OUT=sys.argv[1:4]; T=json.load(open(TL)); FPS=24
inp=[];fl=[];n=0
def add(*a):
    global n; inp.extend(a); n+=1; return n-1
def rnd(x): return round(x*FPS)/FPS
t=0; vs=[]; aus=[]; marks=[]
for i,s in enumerate(T['shots']):
    a,b,sp_=rnd(s['in']),rnd(s['out']),s.get('speed',1); d=rnd((b-a)/sp_)
    if s['src']=='pack':
        k=add('-framerate','24','-i',f'{R}/{T.get('pack','pack')}/f/%04d.jpg'); fl.append(f'[{k}:v]trim=0:{d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{i}]')
    else:
        k=add('-i',f'{R}/dl/{s["src"]}.mp4'); z=s.get('zoom')
        p=s.get('push',0); sc=f"scale=w='2*trunc(540*(1+{p}*t/{d}))':h='2*trunc(960*(1+{p}*t/{d}))':eval=frame:flags=lanczos,crop=1080:1920" if p else 'scale=1080:1920:flags=lanczos'
        crop=f'crop=iw/{z[0]}:ih/{z[0]}:(iw-iw/{z[0]})*{z[1]}:(ih-ih/{z[0]})*{z[2]},' if z else ''
        fl.append(f'[{k}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp_},fps=24,{crop}{sc},unsharp=5:5:0.45,setsar=1,format=yuv420p,trim=0:{d}[v{i}]')
        g=s.get('gain',1)
        fl.append(f'[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={sp_},aresample=48000,volume={g},afade=t=in:d=0.03,afade=t=out:st={max(0,d-.06):.3f}:d=0.06,adelay={int(t*1000)}:all=1[a{i}]'); aus.append(f'[a{i}]')
    vs.append(f'[v{i}]'); marks.append((round(t,3),s['src'],a,b)); t=rnd(t+d)
total=t; fl.append(''.join(vs)+f'concat=n={len(vs)}:v=1:a=0[base]'); cur='base'
for j,c in enumerate(T['caps']):
    k=add('-loop','1','-framerate','24','-t',str(total),'-i',f'{R}/{T.get('capdir','cap')}/{c["id"]}.png')
    fl.append(f'[{k}:v]format=rgba,fade=t=in:st={c["t"]}:d=0.1:alpha=1,fade=t=out:st={c["t"]+c["d"]-.12:.3f}:d=0.12:alpha=1[c{j}]')
    fl.append(f"[{cur}][c{j}]overlay=enable='between(t,{c['t']},{c['t']+c['d']})'[o{j}]"); cur=f'o{j}'
for j,m in enumerate(T['music']):
    k=add('-i',f'{R}/dl/music.mp3'); d=m['out']-m['in']
    fl.append(f'[{k}:a]atrim={m["in"]}:{m["out"]},asetpts=PTS-STARTPTS,aresample=48000,volume={m["gain"]},afade=t=in:d={m.get("fi",.02)},afade=t=out:st={d-m.get("fo",.05):.3f}:d={m.get("fo",.05)},adelay={int(m["at"]*1000)}:all=1[m{j}]'); aus.append(f'[m{j}]')
fl.append(''.join(aus)+f'amix=inputs={len(aus)}:normalize=0:duration=longest,apad,atrim=0:{total},loudnorm=I=-14:TP=-2.5:LRA=9,aresample=48000[aout]')
print('total',total); [print(m) for m in marks]
if OUT!='-': sp.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fl),'-map',f'[{cur}]','-map','[aout]','-t',str(total),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True)
