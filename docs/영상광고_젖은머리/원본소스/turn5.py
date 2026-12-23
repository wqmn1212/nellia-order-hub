"""s5: 드라이기 헤드를 손잡이 축 기준으로 돌리고, 빈자리는 배경+바람선으로 채움"""
import sys,subprocess as sp,numpy as np
from scipy import ndimage as nd
from scipy.spatial import ConvexHull,Delaunay
src,out=sys.argv[1:3]; H,Wd=1280,720
F=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,Wd,3).copy(); F0=F.copy()
yy,xx=np.mgrid[:H,:Wd]
def head(f,box,ring):
    x0,x1,y0,yh,sx,sy=box; a=f.astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>150)&(r-g>28)&(b-g>-2)&(r-b>12)&(r-b<75); z=np.zeros_like(m); z[y0:yh,x0:x1]=m[y0:yh,x0:x1]
    z=nd.binary_opening(z,iterations=2); lab,_=nd.label(z); c=lab==lab[sy,sx]
    cx,cy,rx,ry=ring; c|=((xx-cx)/rx)**2+((yy-cy)/ry)**2<1
    p=np.argwhere(c&(yy<=398)); T=Delaunay(p[ConvexHull(p).vertices]); q=np.c_[yy[y0:399,x0:x1].ravel(),xx[y0:399,x0:x1].ravel()]
    c[y0:399,x0:x1]|=(T.find_simplex(q)>=0).reshape(399-y0,x1-x0)
    return nd.binary_fill_holes(nd.binary_closing(c,iterations=6))
def shift(f,q,c):  # 기준 프레임 대비 이동량
    y0,y1,x0,x1=c; T=q[y0:y1,x0:x1,1].astype(float); best=(1e9,0,0)
    for st,rng in((4,24),(1,4)):
        cy,cx=best[1],best[2]
        for dy in range(cy-rng,cy+rng+1,st):
            for dx in range(cx-rng,cx+rng+1,st):
                if x0+dx<0 or x1+dx>Wd: continue
                e=np.abs(f[y0+dy:y1+dy,x0+dx:x1+dx,1]-T)[::2,::2].mean()
                if e<best[0]: best=(e,dy,dx)
    return best
def run(a,b,ref,box,ring,side):
    q=F0[ref].copy(); m=head(q,box,ring); yh=box[3]
    axis=np.mean([(r[0]+r[-1])/2 for r in(np.where(m[y])[0] for y in range(yh-10,yh-3))])
    ys=np.where(m.any(1))[0]; cols=np.where(m.any(0))[0]; print('axis',round(axis,1),'head',cols[0],cols[-1],ys[0])
    M=nd.binary_dilation(m,iterations=3); M[yh:]=False
    x2=np.clip(np.round(2*axis-xx),0,Wd-1).astype(int); FM=M[yy,x2]
    soft=nd.gaussian_filter(FM.astype(float),0.7); soft*=np.clip((yh-yy)/3,0,1)
    E=nd.binary_dilation(m,iterations=7); E[yh-2:]=False; hole=E&~nd.binary_erosion(FM,iterations=2)&(yy<436)
    bg=q.astype(float)
    for x in np.where(hole.any(0))[0]:
        yv=np.where(E[:,x])[0]; t,bt=yv[0]-1,yv[-1]+1; neck=bt>=yh-5
        A=q[t-3:t,x].mean(0); B=A if neck else q[bt+1:bt+4,x].mean(0)
        if side=='R' and not neck: A=B
        for y in range(t,bt+1): k=(y-t)/max(1,bt-t); bg[y,x]=A*(1-k)+B*k
    bs=nd.gaussian_filter(bg,(0,1.2,0)) ; bg=np.where(hole[...,None],bs,bg)
    hs=np.clip(nd.gaussian_filter(hole.astype(float),0.8)*1.4,0,1)
    edge=cols[0]-14 if side=='L' else cols[-1]+14; quiet=q[:,edge].astype(float)
    c=(ys[0]-8,yh+40,max(0,cols[0]+20),cols[-1]-20)
    for i in range(a,b):
        f0=F0[i].astype(float); e,dy,dx=shift(f0,q.astype(float),c)
        f=nd.shift(f0,(-dy,-dx,0),order=0,mode='nearest') if (dy or dx) else f0
        w=f[:,edge]; s=np.clip((np.abs(w-quiet).max(1)-8)/40,0,1)*0.85
        fill=bg*(1-s[:,None,None])+w[:,None,:]*s[:,None,None]
        g=f*(1-hs[...,None])+fill*hs[...,None]; g=g*(1-soft[...,None])+f[yy,x2]*soft[...,None]
        ch=np.maximum(hs,soft)>0.01
        if dy or dx:
            res=f0.copy(); Y,X=np.where(ch); res[np.clip(Y+dy,0,H-1),np.clip(X+dx,0,Wd-1)]=g[Y,X]; g=res
        F[i]=np.clip(g,0,255).astype(np.uint8); print(i,(round(e,1),dy,dx),end=' ')
    print()
a1,b1,r1,a2,b2,r2=map(int,sys.argv[3:9])
run(a1,b1,r1,(400,640,250,442,560,425),(582.5,352.5,33,44),'L'); run(a2,b2,r2,(120,320,240,443,205,430),(183,352.5,33,44),'R')
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{Wd}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','10','-pix_fmt','yuv420p','-c:a','copy','-shortest',out],stdin=sp.PIPE); p.communicate(F.tobytes())
