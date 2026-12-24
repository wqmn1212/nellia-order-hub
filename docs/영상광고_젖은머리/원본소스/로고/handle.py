"""손잡이 아래쪽(로고·흡입구 구멍)을 헤드가 돌아간 각도에 맞춰 원통으로 다시 그린다
실물 정면 사진 실측: 로고 길이 1.54R, 폭 0.55R / 구멍 17줄, 8.2도 간격, 72도마다 빈 띠. 노즐·버튼·로고·빈 띠가 앞면 한 줄에 있다
사용: handle.py s1|s3|s4|s5 → dl/{s}L.mp4 (1080x1920)"""
import sys; sys.path.insert(0,'bin'); from dry import *; from plate import grow
YAW=np.deg2rad(28.5); Q=1.5; SS=3; b_=.17; TP=.032   # 흡입구 쪽으로 갈수록 가늘어지는 정도
LG=cv2.imread('pack/logo_ink.png',-1)[3:437,4:1197,3]; LG=cv2.rotate(LG,cv2.ROTATE_90_CLOCKWISE).astype(np.float32)/255; LH,LW=LG.shape; INK=np.array([40,25,33],np.float32); HOLE=np.array([82,46,62],np.float32)
def holes(a,v0,R,L):
    """a=앞면 기준 각도(rad) v0=이음선 아래 거리(R 단위) → 구멍이면 1"""
    big_=R>30; n=17 if big_ else 11; m=8.2 if big_ else 11.; e=7.3 if big_ else 8.5; top,end=.30,L-.42; dv=(end-top)/(n-1); r=.0485 if big_ else .068
    k=np.clip(np.round((v0-top)/dv),0,n-1); y=v0-top-k*dv; out=np.zeros(a.shape,bool); A=np.mod(np.degrees(a),72)
    for kk in(0,1):   # 두 줄이 맞물려 있어 이웃 줄도 본다
        o=e+m/2*(k.astype(int)%2); c=np.round((A-o)/m); mx=(7 if big_ else 5)-(k.astype(int)%2); c=np.clip(c,0,mx); out|=(np.radians(A-o-c*m)**2+y**2)<r*r
        k2=np.clip(k+np.sign(y),0,n-1); y=v0-top-k2*dv; k=k2
    return out
def draw(g,f,P,side,prof,lv,grill=True,logo=True,erase=None):
    """P=(x,y,phi,R,L) 이음선 가운데(720 좌표), 기울기, 반지름, 이음선~끝 길이(R 단위)"""
    x,y,phi,R,L=P; t=np.deg2rad(phi); c,n=np.cos(t),np.sin(t); ext=int(R*3.2)+4; x0,x1,y0,y1=max(0,int(x-ext)),min(W,int(x+ext)),max(0,int(y-ext-R*2.4)),min(H,int(y+ext))
    X0,X1,Y0,Y1=[int(round(q*Q)) for q in(x0,x1,y0,y1)]; w,h=X1-X0,Y1-Y0
    if w<4 or h<4: return g
    sx=((np.arange(w*SS)+.5)/SS+X0)/Q; sy=((np.arange(h*SS)+.5)/SS+Y0)/Q; sx,sy=np.meshgrid(sx.astype(np.float32),sy.astype(np.float32))
    v=((sx-x)*n+(sy-y)*c)/R; u=((sx-x)*c-(sy-y)*n)/R/(1-np.where(v>0,TP,.014)*v); th=np.arcsin(np.clip(u,-1,1)); v0=v+b_*(1-np.cos(th)); a=th-side*YAW; in_=np.abs(u)<.905
    dn=lambda m: cv2.resize(m.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    pk=pink(f)[y0:y1,x0:x1]; vis=nd.binary_opening(nd.binary_closing(np.pad(pk,4,mode='edge'),iterations=1),iterations=1)[4:-4,4:-4]; vis=cv2.GaussianBlur(cv2.resize(vis.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR),(0,0),.8); vis=np.clip((vis-.45)*2.5,0,1)
    r=g[Y0:Y1,X0:X1].astype(np.float32); us=dn(u); base=np.stack([np.interp(us,prof[0],prof[1][:,j]) for j in range(3)],-1).astype(np.float32)
    if erase is not None:   # 옛 버튼 그림 지우기
        z=erase[y0:y1,x0:x1].astype(np.float32); z=np.clip(cv2.GaussianBlur(cv2.resize(z,(w,h),interpolation=cv2.INTER_LINEAR),(0,0),1),0,1)[...,None]; r=r*(1-z)+base*z
    if grill:
        z=dn((np.abs(u)<.93)&(v0>.13)&(v0<L-.27)); z=cv2.GaussianBlur(z,(0,0),.7)[...,None]; r=r*(1-z)+base*z
        q=dn(holes(a,v0,R*Q,L)&in_&(v0>.1)&(v0<L-.2))[...,None]*(.80 if R*Q>30 else .72); r=r*(1-q)+HOLE*q
    if logo:
        hw=.555/2; tx=(a/hw+1)*LW/2-.5; ty=((v0-lv)/1.544+.5)*LH-.5; k=LH/(1.544*R*Q*SS); T=cv2.GaussianBlur(LG,(0,0),max(.3,.5*k)); m=cv2.remap(T,tx.astype(np.float32),ty.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)*(np.abs(u)<.985)
        m=(dn(m)*vis*.95)[...,None]; r=r*(1-m)+INK*m
    g[Y0:Y1,X0:X1]=r.clip(0,255).astype(np.uint8); return g
def profile(F,P,idx,rng=(-.36,-.09)):
    """이음선 바로 위 분홍색을 좌우 위치별로 잰다"""
    U=np.linspace(-.9,.9,37); A=[]
    for i in idx:
        x,y,phi,R,L=P[i]; t=np.deg2rad(phi); c,n=np.cos(t),np.sin(t); v=np.linspace(*rng,9)*R; uu,vv=np.meshgrid(U*R,v); vv=vv-b_*R*(1-np.sqrt(1-(uu/R)**2)); A.append(np.stack([nd.map_coordinates(F[i][...,j].astype(np.float32),[y-uu*n+vv*c,x+uu*c+vv*n],order=1) for j in range(3)],-1))
    A=np.median(np.concatenate(A),0); q=A.copy(); 
    for j in range(3): q[:,j]=nd.gaussian_filter1d(np.r_[A[:3,j].max()*np.ones(0),A[:,j]],1)
    bad=np.abs(U)>.82; q[bad]=np.array([q[np.where(~bad)[0][0]] if u<0 else q[np.where(~bad)[0][-1]] for u in U[bad]]); return U,q
def near(F,i,ref,box,r): return track(F[i],F[ref],box,r)
def poses(name,F):
    """프레임 → (이음선 가운데 x,y, 기울기, 반지름, 길이/R), 방향, 로고 위치, 무리 번호"""
    G=[]
    if name=='s1':
        P={}
        for i in range(58,79):
            dx,dy=near(F,i,59 if i==58 else 75,(122,192,632,700 if i==58 else 690),110 if i==58 else 14); P[i]=(155.5+dx,646+dy,1.9,26.6,2.42)
        G.append((P,-1,-1.28,range(62,78,3)))
    if name=='s5':
        P={}
        for i in range(3,27): dx,dy=near(F,i,20,(158,208,955,1012),40); P[i]=(183.9+dx,972.3+dy,1.2,20.6,2.25)
        G.append((P,-1,-1.28,range(10,26,3))); P={}
        for i in range(33,79): dx,dy=near(F,i,60,(536,598,558,640),12); P[i]=(567+dx,570.2+dy,3.8,25.6,2.5)
        G.append((P,-1,-1.45,range(36,76,6))); P={}
        for i in range(84,119): dx,dy=near(F,i,105,(166,230,558,640),12); P[i]=(195.7+dx,570.6+dy,-3.9,25.9,2.46)
        G.append((P,1,-1.28,range(88,116,5)))
    if name=='s4':
        P={}
        for i in range(107,129): dx,dy=near(F,i,126,(296,372,905,1005),360) if i<112 else near(F,i,126,(296,426,905,1005),8); P[i]=(360.4+dx,923.2+dy,{107:-2.6,108:-2.6,109:-2.4,110:-2.,111:-1.}.get(i,-.4),60.3,2.5)
        G.append((P,1,-1.5,range(113,128,3))); P={}
        for i in range(129,190): dx,dy=near(F,i,140,(72,118,570,625),10); P[i]=(95.1+dx,580+dy,-.4,18.4,2.35)
        G.append((P,1,-1.45,range(132,188,8)))
    if name=='s3':
        g=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),(0,0),1).astype(np.float32); ref=30; p0=np.array([538.1,700.6]); ph0,R0=np.deg2rad(14.1),39.0; d0=np.array([np.sin(ph0),np.cos(ph0)]); x0,x1,y0,y1=490,625,640,805; T=g(F[ref])[y0:y1,x0:x1]; P={}
        def run(rng):
            M=np.float32([[1,0,x0],[0,1,y0]]); q=(p0,ph0,R0)
            for i in rng:
                (px,py),ph,R=q; uu=((xx-px)*np.cos(ph)-(yy-py)*np.sin(ph))/R; vv=((xx-px)*np.sin(ph)+(yy-py)*np.cos(ph))/R; mk=((np.abs(uu)<1.02)&(vv>-1.1)&(vv<2.45)).astype(np.uint8)*255
                try: _,M=cv2.findTransformECC(T,g(F[i]),M,cv2.MOTION_AFFINE,(3,150,1e-6),mk,5)
                except cv2.error as e: print('ecc',i)
                c=M@np.float32([p0[0]-x0,p0[1]-y0,1]); d=M[:,:2]@d0; q=(c,np.arctan2(d[0],d[1]),R0*np.hypot(*d)); P[i]=(c[0],c[1],np.degrees(q[1]),q[2],2.5)
        run(range(ref,46)); run(range(ref,4,-1)); k=sorted(P); A=nd.gaussian_filter1d(np.array([P[i] for i in k]),1.3,axis=0,mode='nearest'); P={i:tuple(v) for i,v in zip(k,A)}
        G.append((P,-1,-1.5,range(8,45,6)))
    return G
def step(n,i,g,f,J):
    p,side,pr,lv=J[i]; er=None
    if n=='s3' and i<16:   # 노즐 반대쪽에 남아 있던 옛 버튼·표시등 그림
        t=np.deg2rad(p[2]); u=((xx-p[0])*np.cos(t)-(yy-p[1])*np.sin(t))/p[3]; v=((xx-p[0])*np.sin(t)+(yy-p[1])*np.cos(t))/p[3]; q=f.astype(int)
        skin=(q[...,0]>170)&(q[...,0]-q[...,1]>22)&(q[...,1]-q[...,2]>10); skin=big(nd.binary_opening(skin,iterations=2),300); er=(u>-.32)&(u<.98)&(v>-4.9)&(v<-2.0)&~grow(skin,5)
    o=draw(g.copy(),f,p,side,pr,lv,erase=er)
    if n=='s1' and i==58: d=np.abs(o.astype(int)-g).max(2)>2; w=cv2.GaussianBlur(d.astype(np.float32),(0,0),2)[...,None]; k=cv2.blur(o,(1,11)); o=(o*(1-w)+k*w).astype(np.uint8)   # 움직이는 순간의 번짐
    return o
def guide(g,P):
    x,y,phi,R,L=P; t=np.deg2rad(phi); c,n=np.cos(t),np.sin(t); q=lambda u,v:(int((x+u*R*c+v*R*n)*Q*8),int((y-u*R*n+v*R*c)*Q*8))
    for A in([(-1,-1),(-1,L)],[(1,-1),(1,L)],[(0,-2),(0,L)],[(s,-b_*(1-np.sqrt(1-s*s))) for s in np.linspace(-1,1,21)],[(s,L-.0-b_*(1-np.sqrt(1-s*s))) for s in np.linspace(-1,1,21)]): cv2.polylines(g,[np.array([q(*z) for z in A],np.int32)],False,(0,90,255),1,cv2.LINE_AA,3)
    return g
if __name__=='__main__':
    n=sys.argv[1]; src=f'dl/{n}n.mp4'; F=load(src)
    if n=='s4':   # 111번 프레임 손가락 옆 벽 얼룩을 앞 프레임 벽으로 지움
        b=(slice(690,790),slice(245,325)); a=F[111][b].astype(int); q=F[110][b].astype(int); l=a.sum(2)/3; z=(np.abs(a-q).max(2)>5)&(l>95)&(l<158)&(a[...,0]-a[...,2]<48); z=big(nd.binary_opening(z,iterations=1),60); w=nd.gaussian_filter(nd.binary_dilation(z,iterations=3).astype(float),1.2)*(l>95)*(a[...,0]-a[...,2]<48); F[111][b]=(a*(1-w[...,None])+q*w[...,None]).astype(np.uint8)
    J={}
    for P,side,lv,idx in poses(n,F):
        pr=profile(F,P,idx)
        if n=='s1': print(np.round(pr[1][::6]).tolist())
        for i in P: J[i]=(P[i],side,pr,lv)
        ks=sorted(P); print(n,ks[0],ks[-1],[tuple(np.round(P[i],1).tolist()) for i in ks[::max(1,len(ks)//6)]])
    dbg=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else None
    if dbg:   # 확인용: 원본+안내선 | 결과
        O=[]
        for i in dbg:
            p,side,pr,lv=J[i]; g=cv2.resize(F[i],(1080,1920),interpolation=cv2.INTER_LANCZOS4); o=step(n,i,g.copy(),F[i],J); s=int(p[3]*Q*3.4); cx,cy=int(p[0]*Q),int(p[1]*Q); z=lambda a:cv2.resize(cv2.copyMakeBorder(a,300,300,300,300,cv2.BORDER_CONSTANT)[cy+300-s:cy+300+s,cx+300-int(s*.62):cx+300+int(s*.62)],(300,484),interpolation=cv2.INTER_AREA if s>240 else cv2.INTER_CUBIC); O.append(np.hstack([z(guide(g.copy(),p)),z(o)]))
        cv2.imwrite(f'thick/dbg_{n}.png',cv2.cvtColor(np.hstack(O),cv2.COLOR_RGB2BGR)); sys.exit()
    e=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-c:a','copy',f'dl/{n}L.mp4'],stdin=sp.PIPE)
    for i,f in enumerate(F):
        g=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
        if i in J: g=step(n,i,g,f,J)
        e.stdin.write(g.tobytes())
    e.stdin.close(); e.wait()
