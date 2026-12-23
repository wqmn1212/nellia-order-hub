import json,glob,os,sys,subprocess,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
meta=json.load(open('out/gif/meta.json')); os.makedirs('out/gifs',exist_ok=True)
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def cover(f,w,h,pos):
    s=max(w/f.width,h/f.height); nw,nh=max(w,round(f.width*s)),max(h,round(f.height*s)); f=f.resize((nw,nh),Image.LANCZOS)
    px,py=[float(v)/100 for v in pos.split()]; x,y=round((nw-w)*px),round((nh-h)*py); return f.crop((x,y,x+w,y+h))
def one(a):
    k,m,lossy=a; base=Image.open(f'out/gif/{k}_base.png').convert('RGB'); ov=Image.open(f'out/gif/{k}_ov.png').convert('RGBA'); W,H=base.size
    L=[sorted(glob.glob(f"clip/{c['n']}/*.png")) for c in m['clips']]; N=min(44,max(map(len,L))); N=min(N,40) if len(L)>1 else N
    masks=[]; 
    for c in m['clips']:
        q=Image.new('L',(c['w']*4,c['h']*4),0); ImageDraw.Draw(q).rounded_rectangle((0,0,c['w']*4-1,c['h']*4-1),c['rad']*4,fill=255); masks.append(q.resize((c['w'],c['h']),Image.LANCZOS))
    area=np.zeros((H,W),bool); fr=[]
    prev=[None]*len(L)
    for i in range(N):
        im=base.copy()
        for j,c in enumerate(m['clips']):
            g=L[j]; f=np.asarray(cover(Image.open(g[round(i*(len(g)-1)/(N-1))]).convert('RGB'),c['w'],c['h'],c['pos'])).astype(np.int16)
            if prev[j] is not None:
                d=np.abs(f-prev[j]).max(2); d=np.asarray(Image.fromarray(d.clip(0,255).astype(np.uint8)).resize((c['w']//4,c['h']//4),Image.BOX).resize((c['w'],c['h']),Image.BILINEAR)); keep=(d<7)[...,None]; f=np.where(keep,prev[j],f)
            prev[j]=f; im.paste(Image.fromarray(f.astype(np.uint8)),(c['x'],c['y']),masks[j]); area[c['y']:c['y']+c['h'],c['x']:c['x']+c['w']]=True
        im.paste(ov,(0,0),ov); fr.append(im)
    r0=N-4; fr=fr[r0:]+fr[:r0]
    fd=f'out/frames/{k}'; os.makedirs(fd,exist_ok=True); [f.save(f'{fd}/{i:03d}.jpg',quality=95) for i,f in enumerate(fr[4:]+fr[:4])]
    # shared palette incl. exact background
    s=[fr[i].resize((W//3,H//3),Image.BILINEAR) for i in np.linspace(0,N-1,10).astype(int)]; o=Image.new('RGB',(W//3,H//3*10)); [o.paste(x,(0,t*(H//3))) for t,x in enumerate(s)]
    pal=o.quantize(230,Image.MEDIANCUT,kmeans=2).getpalette()[:230*3]
    st=base.quantize(24,Image.MEDIANCUT,kmeans=1).getpalette()[:24*3]; bg=base.getpixel((2,H-3)); pal=list(bg)+pal+st; pal=(pal+[0]*768)[:768]
    P=Image.new('P',(1,1)); P.putpalette(pal); tile=np.tile(B,(H//4+1,W//4+1))[:H,:W,None]*9*area[...,None]
    q=[Image.fromarray((np.asarray(f)+tile).clip(0,255).astype(np.uint8)).quantize(palette=P,dither=Image.NONE) for f in fr]
    bgm=(np.asarray(base)==np.array(bg)).all(2)&~area&(np.asarray(ov)[...,3]==0)
    def fix(p):
        x=np.asarray(p).copy(); x[bgm]=0; r=Image.fromarray(x,'P'); r.putpalette(pal); return r
    q=[fix(p) for p in q]
    name=f"{k}_{m['name']}.gif"; t=f'out/gifs/_{name}'; d=13 if m['name']=='led_button' else 9
    q[0].save(t,save_all=True,append_images=q[1:],duration=d*10,loop=0,optimize=False,disposal=1)
    subprocess.run(['gifsicle','-O3']+([f'--lossy={lossy}'] if lossy else [])+[t,'-o','out/gifs/'+name],check=True,stderr=subprocess.DEVNULL); os.remove(t)
    z=Image.open('out/gifs/'+name); z.seek(N//2 if z.n_frames>N//2 else 0); r=z.convert('RGB'); 
    return name,W,H,z.n_frames,round(os.path.getsize('out/gifs/'+name)/1e6,2),bg,r.getpixel((2,H-3))
if __name__=='__main__':
    only=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else None; lossy=int(sys.argv[2]) if len(sys.argv)>2 else 70
    J=[(k,m,lossy) for k,m in sorted(meta.items()) if m.get('gif') and (not only or k in only)]
    with ProcessPoolExecutor(4) as e:
        for r in e.map(one,J): print(*r)
