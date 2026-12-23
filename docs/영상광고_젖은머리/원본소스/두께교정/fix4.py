"""벽 거치대를 헤드의 3/4(63/84mm)로 줄이고 헤드 뒤에 바짝 붙임. 드라이기·손은 원본 그대로 앞에 둠"""
import sys; sys.path.insert(0,'bin'); from dry import *
F=load('dl/s4.mp4'); G=F.copy()
def pinch(f,c,rx,ry,k,shift,R2=1.75):
    """타원(rx,ry) 안을 k배로 줄이고 바깥은 부드럽게 이어 붙임. shift=거치대 이동"""
    x0,x1,y0,y1=max(0,int(c[0]-rx*R2)-4),min(W,int(c[0]+rx*R2)+4),max(0,int(c[1]-ry*R2)-4),min(H,int(c[1]+ry*R2)+4); X,Y=xx[y0:y1,x0:x1],yy[y0:y1,x0:x1]
    r0=np.hypot((X-c[0])/rx,(Y-c[1])/ry); w=np.clip((R2-r0)/(R2-1),0,1); w=w*w*(3-2*w); X2,Y2=X-shift[0]*w,Y-shift[1]*w
    r=np.hypot((X2-c[0])/rx,(Y2-c[1])/ry); q=np.where(r<k,r/k,1+(r-k)*(R2-1)/(R2-k)); q=np.where(r>R2,r,q); s=q/np.maximum(r,1e-4)
    o=f.astype(np.float32).copy(); o[y0:y1,x0:x1]=cv2.remap(f.astype(np.float32),(c[0]+(X2-c[0])*s).astype(np.float32),(c[1]+(Y2-c[1])*s).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return o.clip(0,255)
def dryer(f,seed,x0):
    """드라이기+손: 진한 외곽선으로 둘러싸인 분홍 몸통"""
    l=f@np.array([.3,.59,.11]); free=(l>=95)&(xx>=x0); lab,_=nd.label(free); m=lab==lab[seed[1],seed[0]]; return m

import subprocess
def headmask(f,seed,box,thr,gr):
    l=f@np.array([.3,.59,.11]); fr=l>=thr; b=np.zeros((H,W),bool); b[box[2]:box[3],box[0]:box[1]]=True; lab,_=nd.label(fr&b); m=lab==lab[seed[1],seed[0]]; m=nd.binary_fill_holes(nd.binary_closing(np.pad(m,4),iterations=2)[4:-4,4:-4]); m[box[3]-1]|=False; return grow(m,gr)&b
P0=F[103].astype(np.float32); hm=headmask(F[124],(290,350),(180,520,260,600),95,4); print('head',np.where(hm.any(0))[0][[0,-1]],np.where(hm.any(1))[0][[0,-1]])
hs=sprite(93.8,475.6,.294)[1][...,0]
for i in range(101,129):
    f=F[i].astype(np.float32); o=pinch(P0 if 107<=i<112 else F[i],(285,436),107,133,.75,(11,-12),1.5)
    if i<107: m=np.zeros((H,W),bool)
    elif i<112: m=nd.binary_fill_holes(nd.binary_closing(np.pad(big(nd.binary_opening(np.abs(f-P0).max(2)>16,iterations=1),1500),8),iterations=5)[8:-8,8:-8])
    else:
        a=F[i].astype(int); sk=(a[...,0]>185)&(a[...,0]-a[...,1]>28)&(a[...,1]-a[...,2]>12)&(yy>560); m=hm|((yy>=590)&(xx>288))|(grow(nd.binary_opening(sk,iterations=2),5) if i<122 else False)
    e=nd.gaussian_filter(m.astype(np.float32),.7)[...,None]; G[i]=(o*(1-e)+f*e).clip(0,255).astype(np.uint8)
for i in range(129,190):
    f=F[i].astype(np.float32); o=pinch(F[i],(72.5,433),31.5,39.5,.75,(2.5,-4),1.6); e=hs[...,None]; G[i]=(o*(1-e)+f*e).clip(0,255).astype(np.uint8)
save(G,'dl/s4n.mp4','dl/s4.mp4')
