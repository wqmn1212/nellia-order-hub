"""손잡이의 Nellia 로고를 실물 자리(흡입구 이음선에서 손잡이 폭의 0.72배 위, 길이는 폭의 0.79배)에 넣는다. 손가락에 가려지는 부분은 그대로 가린다
사용: logo.py s1|s3|s4|s5 → dl/{s}L.mp4 (1080x1920)"""
import sys; sys.path.insert(0,'bin'); from dry import *
Q=1.5; LG=cv2.imread('pack/logo_ink.png',-1)[3:437,4:1197,3]; LG=cv2.rotate(LG,cv2.ROTATE_90_CLOCKWISE).astype(np.float32)/255; LH,LW=LG.shape; INK=np.array([40,25,33],np.float32)
def put(g,f,x,y,length,phi,cx):
    """x,y=로고 중심(720 좌표) phi=기울기(도, +면 아래가 오른쪽) cx=비스듬히 보이는 만큼 좁힘"""
    s=length*Q/LH; t=np.deg2rad(phi); c,n=np.cos(t),np.sin(t); M=np.float32([[c*s*cx,n*s,0],[-n*s*cx,c*s,0]]); M[:,2]=[x*Q-M[0,0]*LW/2-M[0,1]*LH/2,y*Q-M[1,0]*LW/2-M[1,1]*LH/2]
    k=max(.01,.42/s); A=cv2.warpAffine(cv2.GaussianBlur(LG,(0,0),k),M,(1080,1920),flags=cv2.INTER_LINEAR); R=int(length); x0,x1,y0,y1=[int(v) for v in(max(0,x-R),min(W,x+R),max(0,y-R),min(H,y+R))]
    p=np.zeros((H,W),np.float32); p[y0:y1,x0:x1]=nd.binary_opening(nd.binary_closing(pink(f)[y0:y1,x0:x1],iterations=1),iterations=1); p=cv2.GaussianBlur(cv2.resize(p,(1080,1920),interpolation=cv2.INTER_LINEAR),(0,0),.8); p=np.clip((p-.45)*2.5,0,1)
    a=(A*p*.94)[...,None]; return g*(1-a)+INK*a
def near(F,i,ref,box,r): return track(F[i],F[ref],box,r)
def poses(name,F):
    P={}
    if name=='s1':
        dx,dy=near(F,58,59,(122,192,632,700),110); print('58',dx,dy); P[58]=(161.7+dx,608.7+dy,42,2.6,.96)
        for i in range(59,79): dx,dy=near(F,i,75,(122,192,632,690),14); P[i]=(161.6+dx,608.7+dy,42,2.6,.96)
    if name=='s5':
        for i in range(3,27): dx,dy=near(F,i,20,(158,208,955,1012),40); P[i]=(188.8+dx,942.7+dy,31.2,1,.96)
        for i in range(33,79): dx,dy=near(F,i,60,(536,598,558,640),12); P[i]=(566.4+dx,534.9+dy,39.7,4,1)
        for i in range(84,119): dx,dy=near(F,i,105,(166,230,558,640),12); P[i]=(198.2+dx,533.7+dy,41,-3,1)
    if name=='s4':
        for i in range(107,129): dx,dy=near(F,i,126,(296,372,905,1005),360) if i<112 else near(F,i,126,(296,426,905,1005),8); P[i]=(391+dx,835+dy,94,0,.87)
        for i in range(129,190): dx,dy=near(F,i,140,(72,118,570,625),10); P[i]=(105+dx,554+dy,28,0,.87)
    if name=='s3':
        ref=10; g=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),(0,0),1).astype(np.float32); x0,x1,y0,y1=455,575,640,790; T=g(F[ref])[y0:y1,x0:x1]; mk=np.zeros((H,W),np.uint8); q=F[ref].astype(int); hd=(q[...,0]-q[...,2]>5)&(q[...,0]-q[...,1]>20)&(q[...,0]>90); 
        def run(rng):
            M=np.float32([[1,0,x0],[0,1,y0]])
            for i in rng:
                try: mk=np.zeros((H,W),np.uint8); z=nd.binary_closing(pink(F[i])&(yy>600),iterations=5); mk[big(z,2500)&(yy>636)]=255; _,M=cv2.findTransformECC(T,g(F[i]),M,cv2.MOTION_AFFINE,(3,120,1e-5),mk,5)
                except cv2.error: print('ecc',i,cv2.error)
                yield i,M.copy()
        for r in(range(10,46),range(9,4,-1)):
            for i,M in run(r):
                c=M@np.float32([504.8-x0,653-y0,1]); d=M[:,:2]@np.float32([.247,.969]); P[i]=(c[0],c[1],55.5*np.hypot(*d),np.degrees(np.arctan2(d[0],d[1])),.98)
        k=sorted(P); a=nd.gaussian_filter1d(np.array([P[i] for i in k]),1.5,axis=0,mode='nearest'); P={i:tuple(v) for i,v in zip(k,a)}
    return P
if __name__=='__main__':
    n=sys.argv[1]; src=f'dl/{n}n.mp4'; F=load(src); P=poses(n,F)
    if n=='s4':   # 111번 프레임 손가락 옆 벽 얼룩을 앞 프레임 벽으로 지움
        b=(slice(690,790),slice(245,325)); a=F[111][b].astype(int); q=F[110][b].astype(int); l=a.sum(2)/3; z=(np.abs(a-q).max(2)>5)&(l>95)&(l<158)&(a[...,0]-a[...,2]<48); z=big(nd.binary_opening(z,iterations=1),60); w=nd.gaussian_filter(nd.binary_dilation(z,iterations=3).astype(float),1.2)*(l>95)*(a[...,0]-a[...,2]<48); F[111][b]=(a*(1-w[...,None])+q*w[...,None]).astype(np.uint8); print('얼룩',int(z.sum()))
    ks=sorted(P); print(n,[(i,)+tuple(np.round(P[i],1).tolist()) for i in ks[::max(1,len(ks)//14)]])
    e=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-c:a','copy',f'dl/{n}L.mp4'],stdin=sp.PIPE)
    for i,f in enumerate(F):
        g=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
        if i in P: g=put(g.astype(np.float32),f,*P[i]).clip(0,255).astype(np.uint8)
        e.stdin.write(g.tobytes())
    e.stdin.close(); e.wait()
