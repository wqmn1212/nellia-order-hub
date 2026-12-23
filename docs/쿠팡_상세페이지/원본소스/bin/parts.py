# 설치 그림용 옆모습 노즐(실사에서 따냄), 추가이미지 th_B/th_D 교정
import numpy as np, cv2, sys
from PIL import Image
# 1) 옆모습 노즐
i=np.asarray(Image.open('ref/nozzle_side.jpg').convert('RGB')).astype(np.uint8); H,W=i.shape[:2]
k=W/282; x0,x1,y0,y1=[int(v*k) for v in (20,116,100,268)]; c=i[y0:y1,x0:x1]; g=c.max(2).astype(int)
m=(g<95).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m); j=1+st[1:,4].argmax(); m=(l==j).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),6)>.5).astype(np.uint8); a=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.); ys,xs=np.where(m>0); b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
o=np.dstack([np.clip(c.astype(np.float32)*1.0+16,0,255),a*255]).astype(np.uint8)[b[1]:b[3],b[0]:b[2]]; o=o[:,::-1]; Image.fromarray(o).save('img/nozzle_side.png'); print('옆모습 노즐',o.shape[:2])
T='/home/user/nellia-order-hub/docs/쿠팡_상세페이지/썸네일/'
import shutil,os
for f in ('th_B_set.jpg','th_D_life.jpg'):
    if not os.path.exists('old/r3/'+f): shutil.copy(T+f,'old/r3/'+f)
# 2) th_B: 거치대를 노즐과 같은 지름으로
t=Image.open('old/r3/th_B_set.jpg').convert('RGB'); A=np.asarray(t).astype(int); d=(A.min(2)<246)
cols=np.where(d[:330].any(0))[0]; gaps=np.where(np.diff(cols)>4)[0]; seg=np.split(cols,gaps+1); print([(int(s[0]),int(s[-1])) for s in seg])
def box(s): r=np.where(d[:330,s[0]:s[-1]+1].any(1))[0]; return int(s[0]),int(r[0]),int(s[-1])+1,int(r[-1])+1
M,N=box(seg[0]),box(seg[-1]); hm,hn=M[3]-M[1],N[3]-N[1]; s=hn*1.006/hm; print('거치대',hm,'노즐',hn,'배율',round(s,3))
p=t.crop((M[0]-6,M[1]-6,M[2]+6,M[3]+6)); p2=p.resize((round(p.width*s),round(p.height*s)),Image.LANCZOS); bg=tuple(int(v) for v in A[5,5]); t.paste(bg,(M[0]-6,M[1]-6,M[2]+6,M[3]+6))
cy=(N[1]+N[3])/2; t.paste(p2,(M[2]+6-p2.width,round(cy-p2.height/2))); t.save('out/th_B_set.jpg',quality=93,subsampling=0)
# 3) th_D: 고친 스킨케어 컷을 같은 위치에
t=np.asarray(Image.open('old/r3/th_D_life.jpg').convert('RGB')).astype(np.float32); old=Image.open('old/r3/skin.jpg').convert('RGB'); new=Image.open('img/skin.jpg').convert('RGB')
best=min((np.abs(np.asarray(old.crop((0,y,1792,y+1792)).resize((1000,1000),Image.LANCZOS)).astype(np.float32)[:800]-t[:800]).mean(),y) for y in range(560,609,2)); print('th_D 위치',best); y=best[1]
q=np.asarray(new.crop((0,y,1792,y+1792)).resize((1000,1000),Image.LANCZOS)); r=t.copy().astype(np.uint8); r[120:460,60:330]=q[120:460,60:330]; Image.fromarray(r).save('out/th_D_life.jpg',quality=93,subsampling=0)
