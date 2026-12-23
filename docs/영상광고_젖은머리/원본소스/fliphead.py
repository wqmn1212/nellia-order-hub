"""드라이기 헤드만 제자리 좌우반전 → 링이 상대를 향하게. fliphead.py in.mp4 out.mp4 t0 t1"""
import sys,subprocess as sp,numpy as np
from scipy import ndimage as nd
from PIL import Image
src,out,t0,t1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); H,Wd=1280,720
raw=sp.run(['ffmpeg','-v','error','-i',src,'-vf',f'trim={t0}:{t1},setpts=PTS-STARTPTS','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,Wd,3); res=[];geo=[]
for f in F:
    a=f.astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>195)&(r-g>30)&(b-g>-2)&(r-b>8)&(b>130)&(r-b<75)
    m[:, :300]=False; m=nd.binary_opening(m,iterations=3); m=nd.binary_closing(m,iterations=4)
    lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); c=lab==1+int(np.argmax(sz))
    ys=np.where(c.sum(1)>12)[0]; y0=ys[0]; pts=[]
    for y in range(y0+4,y0+165,2):
        xs=np.where(c[y])[0]
        if len(xs): pts.append((xs[0],y))
    top=[]
    xs0=[p[0] for p in pts]; xl=min(xs0)
    for x in range(xl+30,xl+130,3):
        yy_=np.where(c[:,x])[0]
        if len(yy_): top.append((x,yy_[0]))
    P=np.array(pts+top,float)
    best=None; rng=np.random.default_rng(1)
    for _ in range(600):
        q=P[rng.choice(len(P),3,replace=False)]; A=np.c_[2*q,np.ones(3)]
        try: s_=np.linalg.solve(A,(q**2).sum(1))
        except Exception: continue
        R=np.sqrt(max(s_[2]+s_[0]**2+s_[1]**2,0))
        if not 85<R<140: continue
        e=np.abs(np.hypot(P[:,0]-s_[0],P[:,1]-s_[1])-R); k=(e<2).sum()
        if best is None or k>best[0]: best=(k,s_[0],s_[1],R)
    geo.append(best[1:] if best else (np.nan,)*3)
g=np.array(geo); 
bad=np.isnan(g[:,0])
g=nd.median_filter(np.where(np.isnan(g),np.nanmedian(g,0),g),size=(5,1)); print(bad.sum(),np.round(g[::4],1).tolist()); geo=g
yy,xx=np.mgrid[:H,:Wd]
for f,(cx,cy,R) in zip(F,geo):
    cx=cx+2.5; R=R+6.5
    x2=np.clip(np.round(2*cx-xx),0,Wd-1).astype(int); fl=f[yy,x2].astype(float)
    d=np.hypot(xx-cx,yy-cy); al=np.clip((R-d)/2.0,0,1)
    al*=np.clip((cy+R*0.80-yy)/6,0,1)
    res.append((f*(1-al[...,None])+fl*al[...,None]).astype(np.uint8))
res=np.stack(res)
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{Wd}x{H}','-r','24','-i','-','-ss',str(t0),'-to',str(t1),'-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','10','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',out],stdin=sp.PIPE); p.communicate(res.tobytes())
