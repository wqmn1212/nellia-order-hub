import sys; sys.path.insert(0,'bin'); from dry import *
F=load('dl/s3.mp4')[:48]; ph=np.deg2rad(14.3); d=np.array([np.sin(ph),np.cos(ph)]); p=np.array([np.cos(ph),-np.sin(ph)]); out=[]
for i,f in enumerate(F):
    m=pink(f); m[:,:300]=False; m=nd.binary_opening(m,iterations=3); lab,n=nd.label(m); m=lab==1+np.argmax(nd.sum(m,lab,range(1,n+1)))
    h=nd.binary_fill_holes(nd.binary_closing(m,iterations=5)); ys=np.where(h.any(1))[0]; y0=ys[0]
    c=np.argwhere(h&~nd.binary_erosion(h)&(yy<y0+120))[:,::-1].astype(float); A=np.c_[2*c,np.ones(len(c))]; w=np.ones(len(c))
    for _ in range(12):
        q=np.linalg.lstsq(A*w[:,None],(c**2).sum(1)*w,rcond=None)[0]; R=np.sqrt(q[2]+q[0]**2+q[1]**2); e=np.abs(np.hypot(*(c-q[:2]).T)-R); w=1/(1+(e/1.5)**2)
    L=f.astype(float)@[.3,.59,.11]; row=[]
    for t in np.arange(.9,1.45,.05):
        o=q[:2]+d*t*R; k=np.arange(20,75); g=lambda s:L[tuple(np.clip((o+s*k[:,None]*p)[:,::-1].round().astype(int).T,0,[[1279],[719]]))]
        l,r=g(-1),g(1); a=np.argmax(l<90) if (l<90).any() else -20; b=np.argmax(r<90) if (r<90).any() else -20; row.append((k[0]+a,k[0]+b))
    out.append((q[0],q[1],R)); 
    if i%6==0: print(i,np.round([*q[:2],R],1),row)
np.save('thick/geo3.npy',np.array(out)); g=np.array(out); print(np.round(np.c_[np.arange(48),g][::3],1).tolist())
