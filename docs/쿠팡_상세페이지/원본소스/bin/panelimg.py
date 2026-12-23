# 온도 섹션용 고해상 버튼부 (전원 켜진 스위치 위치) → img/panel.png, 조작 설명용 img/cut_on.png
import sys; sys.path.insert(0,'bin')
from panel import SRC,flip_switch,A
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np, cv2
S=flip_switch(SRC); al=A[...,3].astype(np.uint8)
im=ImageEnhance.Color(ImageEnhance.Brightness(Image.fromarray(np.clip(S,0,255).astype(np.uint8))).enhance(1.1)).enhance(1.15); a=np.asarray(im).astype(np.float32)
H,W=a.shape[:2]; q=a[int(.45*H):int(.7*H),int(.4*W):int(.6*W)].reshape(-1,3); a=a*(np.array([232,176,188.])/np.median(q,0)); t=.85*255; a=np.where(a>t,t+(255-t)*np.tanh((a-t)/(255-t)),a)
x0,y0,w,h=int(W*.2),int(H*.30),1248,2286; p=np.clip(a[y0:y0+h,x0:x0+w],0,255).astype(np.uint8); m=al[y0:y0+h,x0:x0+w]
lab=cv2.cvtColor(p,cv2.COLOR_RGB2LAB).astype(np.float32); ok=(cv2.erode(m,np.ones((9,9)))>250).astype(np.float32); L=lab[...,0]
d=cv2.dilate((np.abs(L-cv2.medianBlur(L.astype(np.uint8),101))>4).astype(np.uint8),np.ones((21,21))).astype(np.float32); d=cv2.GaussianBlur(d,(0,0),6); ww=ok*(1-np.clip(d,0,1))+1e-4
for c,k,s in ((0,.8,30),(1,.95,60),(2,.95,60)):
    b=cv2.GaussianBlur(lab[...,c]*ww,(0,0),s)/cv2.GaussianBlur(ww,(0,0),s); g=(1-np.clip(d,0,1))*k; lab[...,c]=lab[...,c]*(1-g)+b*g
o=Image.fromarray(cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB)); o.putalpha(Image.fromarray(m).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))); o.save('img/panel.png')
f=np.clip(a,0,255).astype(np.uint8).copy(); f[y0:y0+h,x0:x0+w]=np.asarray(o)[...,:3]; r=Image.fromarray(f); r.putalpha(Image.fromarray(al).filter(ImageFilter.MinFilter(5))); r.resize((900,round(900*H/W)),Image.LANCZOS).save('img/cut_on.png')
