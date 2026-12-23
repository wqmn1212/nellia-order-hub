# 노즐 컷: AI가 그린 노즐(머리 폭의 82%)을 실물 사진의 노즐로 바꾸고 실물 비율(75%)로 맞춘다.
import numpy as np, cv2
from PIL import Image
im=np.asarray(Image.open('old/r3/nozzle.jpg').convert('RGB')).astype(np.float32); C=(498.5,975.); HEAD=316; D=HEAD*.752; TILT=4.
H,W=im.shape[:2]; x0,y0,x1,y1=330,805,670,1150; yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); crop=im[y0:y1,x0:x1]
r=np.hypot(xx-499,yy-974.5); th=np.arctan2(yy-974.5,xx-499)
# 1) 노즐이 있던 자리를 본체 색으로: 바깥 고리(r 139~146)의 색을 각도별로 가져와 안쪽으로 이어 채움
A=720; ring=np.zeros((A,3),np.float32)
for rr in np.arange(147,152,1.):
    t=np.arange(A)*2*np.pi/A-np.pi; mx=(499+rr*np.cos(t)).astype(np.float32)[None]; my=(974.5+rr*np.sin(t)).astype(np.float32)[None]; ring+=cv2.remap(im,mx,my,cv2.INTER_LINEAR)[0]/5
ring=cv2.GaussianBlur(np.concatenate([ring]*3)[None],(0,0),14)[0,A:2*A]; ix=((th+np.pi)/(2*np.pi)*A)
fill=cv2.remap(np.concatenate([ring,ring[:2]])[None],(ix%A).astype(np.float32),np.zeros_like(ix,np.float32),cv2.INTER_LINEAR)
mean=ring.mean(0); k=np.clip(1-r/146,0,1)[...,None]; fill=fill*(1-k*.5)+mean*k*.5; fill+=np.random.default_rng(1).normal(0,1.1,r.shape)[...,None]
m=np.clip((147-r)/5,0,1)[...,None]; base=crop*(1-m)+fill*m
# 2) 실물 노즐
q=Image.open('img/part_nozzle.png').convert('RGBA'); n=np.asarray(q).astype(np.float32); a=(n[...,3]>128).astype(np.uint8); a=cv2.morphologyEx(np.pad(a,20),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); a=cv2.erode(a,np.ones((7,7),np.uint8))[20:-20,20:-20].astype(np.float32); hole=(n[...,3]<250)&(a>0); n[...,:3]=np.where(hole[...,None],cv2.inpaint(n[...,:3].astype(np.uint8),cv2.dilate(hole.astype(np.uint8),np.ones((5,5))),4,cv2.INPAINT_TELEA),n[...,:3]).astype(np.float32); md=cv2.medianBlur(n[...,:3].astype(np.uint8),9).astype(np.float32); sp=cv2.dilate(((n[...,:3]-md).max(2)>60).astype(np.uint8),np.ones((5,5)))>0; n[...,:3]=np.where(sp[...,None],md,n[...,:3]); a=cv2.GaussianBlur(a,(0,0),1.); ys,xs=np.where(a>.5); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; d=((xs.max()-xs.min())+(ys.max()-ys.min()))/2+1
S=4; yf,xf=np.mgrid[0:(y1-y0)*S,0:(x1-x0)*S].astype(np.float32); yf=(yf+.5)/S+y0-.5-C[1]; xf=(xf+.5)/S+x0-.5-C[0]; t=np.radians(TILT); s=d/D
u=(xf*np.cos(t)+yf*np.sin(t))*s+cx; u=u.astype(np.float32); v=(-xf*np.sin(t)+yf*np.cos(t))*s+cy; v=v.astype(np.float32)
g=cv2.remap(np.dstack([n[...,:3]*a[...,None],a]).astype(np.float32),u,v,cv2.INTER_LINEAR,borderValue=(0,0,0,0)); g=cv2.resize(g,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
al=np.clip(g[...,3],0,1); rgb=g[...,:3]/np.maximum(al,1e-3)[...,None]
rn=np.hypot(xx-C[0],yy-C[1])/(D/2); lit=np.clip(.55-.45*((xx-C[0])+(yy-C[1])*1.1)/(D),0,1.1)  # 왼쪽 위에서 들어오는 스튜디오 빛
rgb=rgb*1.02+np.array([22,18,22],np.float32)*(.45+.75*lit)[...,None]+np.array([26,20,24],np.float32)*(np.exp(-((rn-.955)/.02)**2)*np.clip(lit,.25,1))[...,None]
sh=cv2.GaussianBlur(np.roll(np.roll(al,4,0),2,1),(0,0),5); sc=cv2.GaussianBlur(al,(0,0),1.6); f=1-np.clip(.26*sh+.22*sc,0,.45); base=base*np.stack([f**.55,f,f**.85],-1)
al=al[...,None]; o=base*(1-al)+rgb*al; out=im.copy(); out[y0:y1,x0:x1]=o; Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('img/nozzle.jpg',quality=95,subsampling=0); print('노즐/머리',round(D/HEAD,3))
