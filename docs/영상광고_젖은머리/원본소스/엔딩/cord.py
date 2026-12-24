"""엔딩 제품컷의 전선부: 실물 사진(parts.png)의 고무 목을 제품컷에 이어 붙이고, 실물 전선(cord.jpg)의 명암 단면을 만든다
사용: cord.py product.png parts.png cord.jpg 출력폴더 → product_cord.png, cordtex.png"""
import sys,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
prod,parts,cord,out=sys.argv[1:5]; LUM=np.array([.3,.59,.11],np.float32)
P=np.array(Image.open(prod).convert('RGBA')).astype(np.float32); H,W=P.shape[:2]
# 1) 고무 목: 실물 사진에서 분홍 테두리 아래 ~ 끝까지
y0,x0=3300,560; q=np.array(Image.open(parts).convert('RGB')).astype(np.float32)[y0:3720,x0:960]; l=q@LUM
lab,_=nd.label(l<120); d=nd.binary_fill_holes(lab==np.argmax(np.bincount(lab.ravel())[1:])+1); r=np.arange(420.)
L=np.array([np.where(v)[0][0] if v.any() else 0 for v in d],float); R=np.array([np.where(v)[0][-1] if v.any() else 0 for v in d],float); a,z=74,346    # 옆선은 이 구간의 실측을 다듬어 쓰고 끝은 둥근 모서리로 마감
C=(L[a:300]+R[a:300]).mean()/2; hw=nd.gaussian_filter1d(((R-L)/2)[a:300],6,mode='nearest'); half=np.r_[np.interp(np.arange(0,a),[0,a],[hw[0]*1.22,hw[0]]),hw,np.full(420-300,hw[-1])]
X=np.arange(400.)[None]; Y=r[:,None]; k=np.clip((Y-(z-16))/16,0,1); hf=half[:,None]-(1-np.sqrt(1-k**2))*13; bulge=z-7*(1-np.sqrt(np.clip(1-((X-C)/hw[-1])**2,0,1)))      # 아래 끝은 원통 단면처럼 살짝 둥글게
al=np.clip(hf-np.abs(X-C)+.5,0,1)*np.clip(bulge-Y+.5,0,1)
core=nd.binary_erosion(d,iterations=4)&(Y>a-6)&(Y<330); rgb=q.copy(); ix=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); rgb=q[ix[0],ix[1]]; rgb=nd.gaussian_filter(rgb,(1.2,1.2,0))
u=(X-C)/half[:,None]; sh=np.clip(1-np.abs(u)**4*.35,.6,1)+.55*np.exp(-((u+.42)/.2)**2); rgb=(rgb*.9+5)*sh[...,None]; rgb+=(np.exp(-((Y-(z-15))/3.2)**2)*np.exp(-(u/.75)**4)*13)[...,None]       # 왼쪽 위 조명의 은은한 광택 + 끝 모서리 빛
s=.84; NH=H+260; o=np.zeros((NH,W,4),np.float32); M=np.float32([[s,0,447.5-C*s],[0,s,2668-(3352-y0)*s]])
A=cv2.warpAffine(al.astype(np.float32),M,(W,NH),flags=cv2.INTER_AREA); B=cv2.warpAffine(rgb.astype(np.float32),M,(W,NH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# 2) 제품컷의 잘린 고무 부분을 지우고 새 고무 목을 분홍 테두리 뒤에 놓음
b=P[...,:3].sum(2); dk=(b<330)&(P[...,3]>60); dk[:2650]=False; lab,_=nd.label(dk); D=lab==np.argmax(np.bincount(lab.ravel())[1:])+1; D=nd.binary_dilation(D,iterations=1); D[:2650]=False; cols=np.arange(W); st=np.array([np.where(v)[0][0] if v.any() else H for v in D.T]); m=np.zeros((H,W),bool); 
cx=cols[st<H]; cx=cx[8:-8]; f_=np.polyfit(cx,st[cx],2); f_=np.polyfit(cx[np.abs(st[cx]-np.polyval(f_,cx))<4],st[cx][np.abs(st[cx]-np.polyval(f_,cx))<4],2)      # 테두리 경계를 매끈한 곡선으로
for x in range(cx[0]-14,cx[-1]+15): m[int(round(np.polyval(f_,x)))-1:,x]=True
side=(np.arange(H)[:,None]>2690); m|=side
pa=P[...,3]/255*(1-nd.gaussian_filter(m.astype(np.float32),.6)); F=np.zeros((NH,W,4),np.float32); F[:H,:,:3]=P[...,:3]; F[:H,:,3]=pa
A[:2640]=0; occ=np.zeros((NH,W),np.float32); occ[:H]=pa; ao=np.clip(nd.gaussian_filter(np.roll(occ,8,0),7),0,1)*(1-occ); B=B*(1-.55*ao[...,None])       # 테두리 바로 아래 그늘
Ao=F[...,3]+A*(1-F[...,3]); C3=(F[...,:3]*F[...,3:]+B*(A*(1-F[...,3]))[...,None])/np.maximum(Ao,1e-4)[...,None]
Image.fromarray(np.dstack([C3,Ao*255]).clip(0,255).astype(np.uint8)).save(out+'/product_cord.png')
print('고무 끝(제품컷 좌표) x=447.5 y=%.0f / 고무 폭 %.0f / 전선 폭 %.1f'%(2668+(z-(3352-y0))*s,2*hw[-1]*s,78*s))
# 3) 전선 단면 명암: 실물 전선이 세로로 지나는 곳을 가로로 읽어 평균
c=np.array(Image.open(cord).convert('RGB')).astype(np.float32)[940:1060,3780:4000]; pr=[]
for v in c:
    t=v@LUM; w=np.where(t<95)[0]; w=w[w>20]; e0,e1=w[0],w[-1]; pr.append(np.stack([np.interp(np.linspace(e0+2,e1-2,64),np.arange(len(v)),v[:,j]) for j in range(3)],1))
pr=np.median(pr,0); pr=nd.gaussian_filter1d(pr,1.5,axis=0,mode='nearest'); t=pr@LUM; print('단면 밝기',np.round(t[::7]).tolist()); 
if t[:32].mean()<t[32:].mean(): pr=pr[::-1]
g=(pr@LUM); g=g[6:-6]; g=np.interp(np.linspace(0,1,64),np.linspace(0,1,len(g)),g); g=(g-g.min())/(g.max()-g.min()); e_=np.linspace(-1,1,64); v=(17+g*47)*(1-.45*np.abs(e_)**5); tex=np.stack([v*.98,v*.98,v*1.02],1); Image.fromarray(tex[None].repeat(4,0).clip(0,255).astype(np.uint8)).save(out+'/cordtex.png')
