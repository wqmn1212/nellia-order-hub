import sys; sys.path.insert(0,'bin'); from dry import *; from plate import *
F=load('dl/s3.mp4')[:48]; G=F.copy(); geo=np.load('thick/geo3.npy'); C=nd.gaussian_filter1d(nd.median_filter(geo,(5,1)),2,axis=0,mode='nearest'); I=np.arange(48.)
phi=14.3; ph=np.deg2rad(phi); d=np.array([np.sin(ph),np.cos(ph)]); p=np.array([np.cos(ph),-np.sin(ph)])
Nd=nd.gaussian_filter1d(np.interp(I,[0,6,12,18,24,30,36,42,47],[97,103,107,112,114,117,118.5,120,121]),2,mode='nearest'); E=[]
for i,f in enumerate(F):   # 목 좌우 외곽선 실측
    L=f.astype(float)@[.3,.59,.11]; ew=70+i/3; l_,r_=[],[]
    for t in range(1,9):
        o=C[i,:2]+d*(Nd[i]+t); k=np.arange(int(ew/2-10),int(ew/2+13)); g=lambda s:L[tuple((o+s*k[:,None]*p)[:,::-1].round().astype(int).T)]
        a,b=g(-1),g(1); 
        if a.min()<90: l_.append(k[np.argmin(a)])
        if b.min()<90: r_.append(k[np.argmin(b)])
    E.append((np.median(l_) if l_ else np.nan,np.median(r_) if r_ else np.nan))
E=np.array(E); ok=[~np.isnan(E[:,j]) for j in(0,1)]; E=np.c_[[np.interp(I,I[ok[j]],E[ok[j],j]) for j in(0,1)]].T; E=nd.gaussian_filter1d(nd.median_filter(E,(5,1)),1.2,axis=0,mode='nearest'); print(np.round(E[::6],1).tolist())
UO=np.array([upper(F,i) for i in range(48)],float); print(UO[::6].tolist()); UO=nd.gaussian_filter1d(nd.median_filter(UO,(5,1)),2,axis=0,mode='nearest')
c0=C[40,:2]; body=np.median(F[40][280:310,430:460].reshape(-1,3),0); nc=None; print(body)
def one(i):
    f=F[i].astype(np.float32); c=C[i,:2]; l,r=E[i]; nw=l+r+0.; a=c+d*Nd[i]+p*(r-l)/2; s=(70+i/3)/131
    u=(xx-a[0])*p[0]+(yy-a[1])*p[1]; v=(xx-a[0])*d[0]+(yy-a[1])*d[1]
    ai=f.astype(int); skin=(ai[...,0]>170)&(ai[...,0]-ai[...,1]>22)&(ai[...,1]-ai[...,2]>10); front=grow(nd.binary_opening(skin&(np.abs(u)<nw/2-2)&(v>-30)&(v<70),iterations=1),4)&(v>-34)
    rd=np.interp(i,[0,47],[98,113])+5; cx,cy=c[0]+2.5,c[1]; m=(np.hypot(xx-cx,yy-cy)<rd)|(pink(F[i])&(np.abs(u)<nw*.8)&(v>-45)&(v<1)); m=grow(m,4)&(v<2)&~front
    bg,keep,m=plate(F,i,cx,cy,rd+3,m,UO[i])
    fl=(u>nw/2-3)&(u<nw*.85)&(v>-48)&(v<3); ex=cv2.remap(f,(a[0]+u*p[0]+5*d[0]).astype(np.float32),(a[1]+u*p[1]+5*d[1]).astype(np.float32),cv2.INTER_LINEAR); bg=np.where(fl[...,None],ex,bg)
    e=nd.gaussian_filter((m|keep).astype(np.float32),.6)[...,None]*(v<2)[...,None]*(~front)[...,None]
    na,_=neckarea(F[i],a[0],a[1],nw,60,phi); hc=np.median(f[pink(F[i])&~front&(np.abs(u)<nw*.3)&(v>8)&(v<34)].reshape(-1,3),0); o=sprite(a[0],a[1],s,phi,True,body,neck=nw/(128*s),cut=(NY+5,NY+24),neckcol=hc); w=np.maximum(np.clip(3-v,0,1)*(~front),nd.gaussian_filter((na&~front).astype(np.float32),.6)); al=o[1]*w[...,None]
    g=f*(1-e)+bg*e; return (g*(1-al)+np.minimum(o[0]/np.maximum(o[1],1e-3),255)*al).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    import multiprocessing as mp; cv2.setNumThreads(1)
    with mp.get_context('fork').Pool(4) as P: G[:]=np.stack(P.map(one,range(48),4))
    save(G,'dl/s3n.mp4','dl/s3f.mp4')
