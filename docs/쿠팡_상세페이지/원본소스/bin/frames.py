# clip -> normalized frames in clip/<name>/NNN.png ; spec: src,(t0,t1) sec,n_move,n_hold_start,n_hold_end,crop(rel),out width,gain,sat
import sys,os,subprocess,json,shutil,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageEnhance, ImageSequence
S={
 'scale':  ('mp4/k49.mp4',(0.35,2.90),24,0,16,(0,.22,1,.80),620,1.16,1.08),
 'umb':    ('gif/umbrella.gif',(0,27),24,2,14,(0,.19,1,.83),368,1.14,1.05),
 'water':  ('gif/bottle_scale.gif',(0,18),20,2,18,(0,.17,1,.81),368,1.14,1.05),
 'balloon':('mp4/k57.mp4',(2.6,9.8),44,0,0,(0,0,1,.99),620,1.12,1.12),
 'snap':   ('gif/nozzle_snap.gif',(0,14),15,3,12,(0,.10,1,.90),368,1.14,1.06),
 'rot':    ('gif/nozzle_rot.gif',(0,77),40,0,0,(0,.14,1,.94),368,1.12,1.06),
 'step1':  ('gif/step1.gif',(0,59),40,0,0,(0,.16,1,.96),368,1.14,1.0),
 'step2':  ('gif/step2.gif',(4,38),34,0,6,(0,.16,1,.96),368,1.14,1.0),
 'step3':  ('gif/step3.gif',(3,35),32,0,8,(0,.16,1,.96),368,1.14,1.12),
 'z1':     ('gif/step1.gif',(0,59),40,0,0,(.14,.16,.90,.83),368,1.16,1.0),
 'z2':     ('gif/step2.gif',(4,38),34,0,6,(.12,.24,.88,.91),368,1.16,1.0),
 'z3':     ('gif/step3.gif',(3,35),32,0,8,(.17,.17,.93,.84),368,1.16,1.15),
 'w2':     ('gif/w2_led.gif',(0,26),27,0,16,(0,.02,1,.98),368,1.14,1.06),
 'candle': ('gif/candle_row.gif',(0,34),34,4,10,(0,0,1,1),640,1.0,1.1),
 'ball1':  ('gif/ball1.gif',(0,57),36,0,0,(.18,0,.80,1),405,1.13,1.12),
 'ball2':  ('gif/ball2.gif',(0,55),36,0,0,(.18,0,.80,1),347,1.13,1.12),
 'doll':   ('gif/doll.gif',(0,20),21,0,15,(0,0,1,1),654,1.13,1.08),
 'bottle': ('gif/bottle_fly.gif',(0,18),19,0,17,(0,0,1,1),654,1.13,1.08),
 'coin':   ('mp4/k46.mp4',(1.5,3.35),26,2,8,(0,0,1,1),654,1.16,1.08),
 'stone':  ('gif/stone.gif',(0,22),30,0,6,(0,0,1,1),640,1.13,1.08),
 'thermal':('gif/thermal.gif',(0,40),36,2,8,(0,0,1,1),640,1.0,1.0),
 'wig':    ('gif/wig.gif',(0,44),40,0,0,(0,0,1,1),654,1.13,1.08),
 'filter': ('mp4/k51.mp4',(0.9,3.4),40,2,4,(.0,.30,1,.98),620,1.14,1.08),
}
def one(n):
    src,rg,nm,hs,he,cr,w,g,sat=S[n]; d='clip/'+n; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    if src.endswith('.gif'):
        im=Image.open(src); fr=[f.convert('RGB') for f in ImageSequence.Iterator(im)]
        a,b=rg or (0,len(fr)-1); idx=[round(x) for x in np.linspace(a,min(b,len(fr)-1),nm)]; fr=[fr[i] for i in idx]
    else:
        W,H=[int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],text=True).strip().split(',')[:2]]
        raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(rg[0]),'-t',str(rg[1]-rg[0]),'-i',src,'-vf','fps=%f'%(nm/(rg[1]-rg[0])),'-f','rawvideo','-pix_fmt','rgb24','-'])
        k=len(raw)//(W*H*3); A=np.frombuffer(raw[:k*W*H*3],np.uint8).reshape(k,H,W,3); fr=[Image.fromarray(A[i]) for i in range(min(k,nm))]
    out=[]
    for f in fr:
        bx=(round(cr[0]*f.width),round(cr[1]*f.height),round(cr[2]*f.width),round(cr[3]*f.height)); f=f.crop(bx)
        if f.width>w: f=f.resize((w,round(w*f.height/f.width)),Image.LANCZOS)
        if g!=1:
            x=np.asarray(f).astype(float)*g; x=255*(1-np.exp(-x/255*2.2))/(1-np.exp(-2.2))*.35+np.clip(x,0,255)*.65; f=Image.fromarray(np.clip(x,0,255).astype(np.uint8))
        if sat!=1: f=ImageEnhance.Color(f).enhance(sat)
        if n=='rot':
            x=np.asarray(f).astype(float); sa=x.max(2)-x.min(2); k=np.clip((sa-14)/20,0,1)[...,None]; f=Image.fromarray(np.clip(x*(1-k)+x*np.array([1.04,1.0,.93])*k,0,255).astype(np.uint8))
        out.append(f)
    out=[out[0]]*hs+out+[out[-1]]*he
    for i,f in enumerate(out): f.save(f'{d}/{i:03d}.png')
    return n,len(out),out[0].size
if __name__=='__main__':
    ks=sys.argv[1:] or list(S)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(one,ks): print(*r)
