"""'탁!' 장면(s4)에서 비율이 맞는 드라이기 헤드+목을 떼어 투명 그림으로 저장"""
import subprocess as sp,numpy as np,cv2
from scipy import ndimage as nd
r=sp.run(['ffmpeg','-v','error','-i','dl/s4.mp4','-vf','trim=start_frame=122:end_frame=128,setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,1280,720,3); print(len(F),[int(np.abs(F[i].astype(int)-F[2])[250:640,170:500].mean()*100) for i in range(len(F))])
f=F[2].astype(float)
lum=f@[.3,.59,.11]; dark=lum<95
Y0,Y1=270,760
free=~dark; free[:Y0]=False; free[Y1:]=False
lab,_=nd.label(free); body=lab==lab[350,290]      # 헤드 겉면
m=nd.binary_fill_holes(nd.binary_closing(body,iterations=2)|body); m[Y1-1:]=body[Y1-1:]
ys=np.where(m.any(1))[0]; print('body',np.where(m.any(0))[0][[0,-1]],ys[[0,-1]])
m=nd.binary_dilation(m,iterations=5)&(nd.binary_dilation(m,iterations=1)|dark)
m=nd.binary_fill_holes(m); m[Y1:]=False
m2=np.vstack([m[:Y1],np.repeat(m[Y1-1:Y1],1280-Y1,0)]); m=(nd.gaussian_filter(m2.astype(float),4)>.5); m[Y1:]=False   # 외곽 계단 제거
a=nd.gaussian_filter(m.astype(float),.9)
x=np.where(m.any(0))[0]; y=np.where(m.any(1))[0]; print('sprite',x[[0,-1]],y[[0,-1]])
for yy in(520,540,560,580,600,640,700,750): q=np.where(m[yy])[0]; print(yy,q[0],q[-1],(q[0]+q[-1])/2,q[-1]-q[0]+1)
o=np.dstack([f,a*255])[260:760,210:510].clip(0,255).astype(np.uint8); cv2.imwrite('thick/sprite.png',cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA))
g=np.full((500,300,3),(90,200,120),float); al=o[...,3:]/255.; cv2.imwrite('thick/sprite_v.png',cv2.resize((g*(1-al)+o[...,:3]*al)[...,::-1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
