# 실물 사진(raw/cut_front.png)의 버튼·아이콘·로고를 AI 컷 손잡이에 원통 투영으로 얹는다
from PIL import Image
import numpy as np, cv2, sys
c=Image.open('raw/cut_front.png').convert('RGBA'); c=c.crop(c.getbbox()); A=np.asarray(c).astype(np.float32); SRC=A[...,:3].copy()
XC,R,Y0,YB,Y1=1045.,485.,2281.,3500.,4939.; K=2081*.6/819  # panel units
def flip_switch(S):   # 전원 켜진 상태(2단): 스위치 손잡이를 위로
    x0,x1,y0,y1=[round(v) for v in (2081*.2+326*K,2081*.2+506*K,6349*.30+226*K,6349*.30+478*K)]
    p=S[y0:y1,x0:x1].copy(); f=p[::-1]; m=np.zeros(p.shape[:2],np.float32); m[14:-14,14:-14]=1; m=cv2.GaussianBlur(m,(0,0),6)[...,None]; S=S.copy(); S[y0:y1,x0:x1]=p*(1-m)+f*m; return S
def specks(S):
    m=np.zeros(S.shape[:2],np.uint8)
    for x,y,r in ((456,553,6),(256,1162,6),(421,408,6)): cv2.circle(m,(round(2081*.2+x*K),round(6349*.30+y*K)),round(r*K),255,-1)
    return cv2.inpaint(S.astype(np.uint8),m,7,cv2.INPAINT_TELEA).astype(np.float32)
SRC=specks(SRC)
def ratio(S):
    sub=S[2100:4960,480:1610]; s=cv2.resize(sub,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); L=s.mean(2); d=np.abs(L-cv2.medianBlur(L.astype(np.uint8),101).astype(np.float32))>5
    d=cv2.dilate(d.astype(np.uint8),np.ones((9,9))).astype(np.float32); w=1-d; w[:, :6]=0; w[:,-6:]=0
    b=np.dstack([cv2.GaussianBlur(s[...,k]*w,(0,0),26)/np.maximum(cv2.GaussianBlur(w,(0,0),26),1e-3) for k in range(3)])
    q=np.clip(s/b,.12,1.35); box=np.zeros_like(L); 
    for x0,y0,x1,y1 in ((900,2240,1340,2640),(960,2700,1240,3230),(890,3120,1220,3600),(850,3850,1240,4690)): box[(y0-2100)//4:(y1-2100)//4,(x0-480)//4:(x1-480)//4]=1
    box=cv2.GaussianBlur(box,(0,0),5)[...,None]; return 1+(q-1)*box
RA={False:ratio(SRC),True:ratio(flip_switch(SRC))}
LED=[(1052,y) for y in (3175,3048,2920,2790)]  # 냉풍 미온풍 온풍 열풍
def apply(src,dst,p0,p1,r0,r1,th,on=False,ymax=4800,led=None,clean=((880,2230,1360,3580),),al=1.,hand=None):
    im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); H,W=im.shape[:2]; p0=np.array(p0,float); p1=np.array(p1,float); L=np.hypot(*(p1-p0)); u=(p1-p0)/L; v=np.array([u[1],-u[0]]); v=v if v[0]>0 else -v; th=np.radians(th)
    S=4; x0=int(min(p0[0],p1[0])-r0*1.2); x1=int(max(p0[0],p1[0])+r0*1.2); y0=int(min(p0[1],p1[1])-r0*.6); y1=int(max(p0[1],p1[1])+r0*.6)
    x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
    X,Y=np.meshgrid((np.arange((x1-x0)*S)+.5)/S+x0,(np.arange((y1-y0)*S)+.5)/S+y0)
    t=((X-p0[0])*u[0]+(Y-p0[1])*u[1])/L; s=((X-p0[0])*v[0]+(Y-p0[1])*v[1])/(r0+(r1-r0)*t); ok=np.abs(s)<.985; ph=np.arcsin(np.clip(s,-.985,.985))-th
    sx=XC+R*np.sin(ph); sy=Y0+t*(Y1-Y0); ok&=(np.abs(ph)<1.45)
    down=lambda M: cv2.resize(M.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    crop=im[y0:y1,x0:x1]
    # 1) AI가 그린 아이콘 지우기
    m=np.zeros(X.shape,np.float32)
    for a,b,c_,d in clean: m=np.maximum(m,(ok&(sx>a)&(sx<c_)&(sy>b)&(sy<d)&(np.abs(s)<.9)).astype(np.float32))
    m=down(m); 
    if hand is not None: m=m*(1-hand[y0:y1,x0:x1])
    # 축 방향 보간: 같은 원주각의 위/아래 깨끗한 면에서 채움
    c8=np.clip(crop,0,255).astype(np.uint8); fill=cv2.inpaint(c8,(m>.02).astype(np.uint8)*255,5,cv2.INPAINT_TELEA).astype(np.float32); fs=cv2.GaussianBlur(fill,(0,0),max(1.5,r0*.05)); g=np.random.default_rng(3).normal(0,1.0,m.shape)[...,None]
    mm=cv2.GaussianBlur(m,(0,0),1.2)[...,None]; base=crop*(1-mm)+(fs+g)*mm
    # 2) 실물 버튼부 투영
    Q=RA[on]; q=cv2.remap(Q.astype(np.float32),((sx-480)/4-.5).astype(np.float32),((sy-2100)/4-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1)); q[~ok]=1; q[sy>ymax]=1; q=down(q); q=1+(q-1)*al
    if hand is not None: q=1+(q-1)*(1-hand[y0:y1,x0:x1])[...,None]
    o=base*q
    if led:
        i,col=led; lx,ly=LED[i]; tt=(ly-Y0)/(Y1-Y0); rr=r0+(r1-r0)*tt; ph=np.arcsin((lx-XC)/R)+th; c0=p0+(p1-p0)*tt+v*rr*np.sin(ph); D=np.hypot(X-c0[0],Y-c0[1])/(rr/485*20); col=np.array(col,np.float32)
        for k,(aa,rad) in enumerate(((.38,3.2),(.85,1.15))): w=down(aa*np.exp(-(D/rad)**(2 if k==0 else 6)))[...,None]; o=o*(1-w)+(col if k==0 else col*.75+255*.25)*w
    out=im.copy(); out[y0:y1,x0:x1]=o; Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(dst,quality=95,subsampling=0); return out
def skinmask(src,box):  # 손가락 가림 처리
    a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); m=((a[...,0]-a[...,2]>32)&(a[...,1]>a[...,2]-2)).astype(np.float32); z=np.zeros_like(m); x0,y0,x1,y1=box; z[y0:y1,x0:x1]=m[y0:y1,x0:x1]; return cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5))),(0,0),1.2)
BLUE,ORG,RED=(70,150,255),(255,140,30),(235,40,40)
if __name__=='__main__':
    J=dict(hero=lambda:apply('gen2/4.png','img/hero.jpg',(363,1243),(356.5,1592),67,61.5,43.5,True,led=(2,ORG)),
      coffee=lambda:apply('gen2/5.png','img/coffee.jpg',(434,893),(419,1167),58,54,44,True,led=(1,BLUE)),
      brush=lambda:apply('gen2/6.png','img/brush.jpg',(380.5,1028),(374.5,1384),66.5,65.5,42.5,True,led=(2,ORG)),
      skin=lambda:apply('gen/1.png','img/skin.jpg',(478.5,1227),(474,1557),68.5,61,40.5,True,led=(1,BLUE)),
      beauty=lambda:apply('gen2/8.png','img/beauty.jpg',(479,1156),(441,1570),76,72,.8,ymax=3640,hand=skinmask('gen2/8.png',(380,1335,620,1600))),
      nozzle=lambda:apply('gen2/23.png','img/nozzle.jpg',(479,1155),(441,1571),76,72,.8,ymax=3640,hand=skinmask('gen2/23.png',(380,1335,620,1600))))
    C=((880,2230,1360,3640),); CL=C+((800,3700,1290,4860),)
    J.update(pc_wind=lambda:apply('old/pc_wind.jpg','img/pc_wind.jpg',(830,753),(831,1335),123.5,124,42,True,led=(1,BLUE),clean=CL),
      fl_quince=lambda:apply('old/fl_quince.jpg','img/fl_quince.jpg',(631,725),(939,1235),115,112,28,ymax=3640,clean=C),
      fl_cherry=lambda:apply('old/fl_cherry.jpg','img/fl_cherry.jpg',(632.5,774.5),(826.5,1186),83,81.5,25,ymax=3640,clean=C),
      fl_peony=lambda:apply('old/fl_peony.jpg','img/fl_peony.jpg',(645,1072.4),(1057.5,1188.4),86,86.3,1.5,ymax=3640,clean=C))
    from pathlib import Path
    if Path('gen2/31.png').exists(): J['still']=lambda:apply('gen2/31.png','img/still.jpg',(908,1131),(1137,1648),105,102,21)
    for n in (sys.argv[1:] or J): J[n](); print(n)
