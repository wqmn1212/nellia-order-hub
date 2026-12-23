import sys; sys.path.insert(0,'bin'); from dry import *
F=load('dl/s1.mp4'); P=np.median(F[50:56],0).astype(np.float32); print('plate',np.abs(F[75][330:480,240:280].astype(int)-P[330:480,240:280]).mean())
q=F[75].copy(); body=np.median(q[350:372,150:190].reshape(-1,3),0); print('body',body,BODY)
b=(118,176,494,560); neck0=(147.5,492.)
hist=[]; nc=np.median(q[500:515,155:170].reshape(-1,3),0); print('nc',nc)
for i in range(57,79):
    f=F[i].astype(np.float32); dx,dy=track(F[i],q,b,150 if i<59 else 25); f0=f.copy()
    ax,ay=neck0[0]+dx,neck0[1]+dy
    nx,nw=neckfit(f0,ax,ay,29); hist.append((nx-ax,nw)); nx=ax+np.median([h[0] for h in hist[-5:]]); nw=np.median([h[1] for h in hist[-5:]])
    d=np.abs(f-P).max(2)>14; R=np.hypot(xx-(ax-6),yy-(ay-83))<96; m=(d&R)|(d&(np.abs(xx-ax)<48)&(yy>ay-40)); m&=yy<ay+4
    m=nd.binary_fill_holes(nd.binary_closing(m,iterations=3)); m=nd.binary_dilation(m,iterations=5)&(yy<ay+4)&(xx<ax+100)
    e=nd.gaussian_filter(m.astype(np.float32),1.2)*np.clip(ay+2-yy,0,1); e=e[...,None]
    na,v=neckarea(F[i],nx,ay,nw,60); o=sprite(nx,ay,.455,.3,True,body,neck=nw/(128*.455),neckcol=nc,blur=9 if i<59 else 0); al=o[1]*np.maximum(np.clip(ay+3-yy,0,1),nd.gaussian_filter(na.astype(np.float32),.6))[...,None]
    g=f*(1-e)+P*e; F[i]=(g*(1-al)+np.minimum(o[0]/np.maximum(o[1],1e-3),255)*al).clip(0,255).astype(np.uint8); print(i,round(dx,1),round(dy,1),round(nx-ax,1),nw,end=' | ')
save(F,'dl/s1n.mp4','dl/s1.mp4')
