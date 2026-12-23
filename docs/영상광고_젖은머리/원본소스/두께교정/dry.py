"""비율이 맞는 드라이기 그림(sprite)을 프레임마다 같은 자리에 넣는 공용 함수"""
import subprocess as sp,numpy as np,cv2
from scipy import ndimage as nd
H,W=1280,720; yy,xx=np.mgrid[:H,:W].astype(np.float32)
S=cv2.cvtColor(cv2.imread('thick/sprite.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32); S[...,3]/=255
AX,NY,TOP,CY=362-210,580-260,282-260,414-260   # 손잡이 축, 목 시작, 꼭대기, 헤드 중심(그림 좌표)
_in=nd.distance_transform_edt(np.pad(S[...,3]>.5,((0,1),(1,1)),constant_values=((0,1),(0,0))))[:-1,1:-1]; _in=nd.gaussian_filter(_in,1.5)   # 외곽선을 영상 그림체 굵기로
_k=np.clip((7.5-_in)/2,0,1)[...,None]; S[...,:3]=S[...,:3]*(1-_k)+np.array([34,16,24],np.float32)*_k
_v=np.clip((np.arange(S.shape[0])-(NY-50))/50,0,1)[:,None]; _u=np.clip((128-np.arange(S.shape[1]))/6,0,1)[None]   # 손잡이 옆 그늘을 목에서 자연스럽게 없앰
_h=np.median(S[NY+5:NY+30,140:170,:3].reshape(-1,3),0); _w=(_v*_u)[...,None]*(1-_k); S[...,:3]=S[...,:3]*(1-_w)+_h*_w
BODY=np.median(S[60:120,60:110,:3].reshape(-1,3),0)
def load(p):
    r=sp.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; return np.frombuffer(r,np.uint8).reshape(-1,H,W,3).copy()
def save(F,out,src):
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','10','-pix_fmt','yuv420p','-c:a','copy',out],stdin=sp.PIPE); p.communicate(F.tobytes())
def pink(f):
    a=f.astype(int);r,g,b=a[...,0],a[...,1],a[...,2]; return (r>150)&(r-g>28)&(b-g>-2)&(r-b>8)&(r-b<75)
S0=S.copy(); S0[NY-6:NY+52,162:212,:3]=_h   # 전환 버튼 없는 판(원래 영상의 버튼을 그대로 쓸 때)
def sprite(ax,ay,s,phi=0,mirror=False,body=None,neck=None,cut=None,blur=0,neckcol=None):
    """ax,ay=목 위치, s=배율, phi=기울기(도, +면 머리가 왼쪽), cut=(시작,끝) 그림좌표에서 아래 자르기"""
    G=(S0 if cut else S).copy(); g1=np.ones(3,np.float32) if body is None else (np.asarray(body)/BODY).astype(np.float32); g2=g1 if neckcol is None else (np.asarray(neckcol)/_h).astype(np.float32)
    t_=np.clip((np.arange(G.shape[0])-(NY-45))/45,0,1)[:,None,None]; G[...,:3]*=g1*(1-t_)+g2*t_
    v=np.arange(G.shape[0],dtype=np.float32)[:,None]
    if cut: G[...,3]*=np.clip((cut[1]-v)/(cut[1]-cut[0]),0,1)
    if neck:   # 목 아래 손잡이 폭 맞춤
        k=np.interp(v[:,0],[NY-90,NY],[1,neck])[:,None]; u=np.arange(G.shape[1],dtype=np.float32)[None]
        G=cv2.remap(G,(AX+(u-AX)/k).astype(np.float32),np.repeat(v,G.shape[1],1).astype(np.float32),cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    G=np.dstack([G[...,:3]*G[...,3:],G[...,3]])
    ss=.55/s if s<.55 else 0
    if ss: G=cv2.GaussianBlur(G,(0,0),ss)
    t=np.deg2rad(phi); c,n=np.cos(t),np.sin(t); m=-1 if mirror else 1
    # 화면 = 목 + R(phi)*s*(m*(u-AX), v-NY)
    M=np.array([[c*s*m, n*s, 0],[-n*s*m, c*s,0]],np.float32); M[:,2]=[ax-M[0,0]*AX-M[0,1]*NY, ay-M[1,0]*AX-M[1,1]*NY]
    o=cv2.warpAffine(G,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=(0,0,0,0)); 
    if blur: o=cv2.blur(o,(1,blur))
    return o[...,:3].clip(0,255),o[...,3:].clip(0,1),M
def over(b,o): return b*(1-o[1])+np.minimum(o[0],255*o[1])
def track(f,q,box,r=30):
    x0,x1,y0,y1=box; X0,Y0=max(0,x0-r),max(0,y0-r); a=cv2.matchTemplate(f[Y0:y1+r,X0:x1+r],q[y0:y1,x0:x1],cv2.TM_SQDIFF_NORMED); _,_,l,_=cv2.minMaxLoc(a); y,x=l[1],l[0]
    dx=dy=0.
    if 0<x<a.shape[1]-1: p=a[y,x-1:x+2]; dx=(p[0]-p[2])/(2*(p[0]-2*p[1]+p[2])+1e-9)
    if 0<y<a.shape[0]-1: p=a[y-1:y+2,x]; dy=(p[0]-p[2])/(2*(p[0]-2*p[1]+p[2])+1e-9)
    return X0+x+dx-x0,Y0+y+dy-y0

def neckfit(f,ax,ay,half,rows=(4,12)):
    """목 양쪽 외곽선(가장 어두운 열)을 찾아 축과 폭(외곽선 중심 간)을 돌려준다"""
    L=[];Rr=[]
    for y in range(int(round(ay))+rows[0],int(round(ay))+rows[1]):
        l=f[y]@np.array([.3,.59,.11]); c=int(round(ax)); 
        a=np.arange(c-int(half*1.35),c-int(half*.7)); b=np.arange(c+int(half*.7),c+int(half*1.35))
        L.append(a[np.argmin(l[a])]); Rr.append(b[np.argmin(l[b])])
    l,r=np.median(L),np.median(Rr); return (l+r)/2+.5,r-l

def radial(f,cx,cy,mask,k=.35,pad=2,rows=None):
    """가려졌던 배경: 마스크 가장자리 바로 바깥 색을 중심 방향으로 끌어와 채움"""
    n=720; th=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.arange(0,220,1.)
    X=cx+np.outer(np.cos(th),rr); Y=cy+np.outer(np.sin(th),rr)
    v=cv2.remap(mask.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_NEAREST)>.5
    R=np.where(v.any(1),n and v.shape[1]-1-np.argmax(v[:,::-1],1),0)+pad; R=nd.gaussian_filter1d(R.astype(float),3,mode='wrap')
    w=230; x0,x1,y0,y1=max(0,int(cx)-w),min(W,int(cx)+w),max(0,int(cy)-w),min(H,int(cy)+w); X_,Y_=xx[y0:y1,x0:x1],yy[y0:y1,x0:x1]
    r=np.hypot(X_-cx,Y_-cy); t=np.mod(np.arctan2(Y_-cy,X_-cx),2*np.pi)/(2*np.pi)*n
    Rm=np.interp(t.ravel(),np.arange(n+1),np.r_[R,R[0]]).reshape(r.shape); q=np.where(r<Rm,Rm+(Rm-r)*k,r); s_=q/np.maximum(r,1e-3)
    o=f.astype(np.float32).copy(); o[y0:y1,x0:x1]=cv2.remap(f.astype(np.float32),(cx+(X_-cx)*s_).astype(np.float32),(cy+(Y_-cy)*s_).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if rows:
        for y in range(int(rows[0]),int(rows[1])):
            q=np.where(mask[y])[0]
            if len(q): o[y,q[0]:int(cx)+1]=f[y,max(0,q[0]-4):q[0]-1].mean(0); o[y,int(cx)+1:q[-1]+1]=f[y,q[-1]+2:q[-1]+5].mean(0)
    return o

def grow(m,r): return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0

def big(m,k=800):
    lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)) if n else []; return np.isin(lab,1+np.where(np.array(sz)>k)[0])
def neckarea(f,ax,ay,nw,down,phi=0):
    """손 위로 드러난 손잡이(분홍) 영역: 여기까지만 새 그림으로 덮고 손가락은 그대로 앞에 둠"""
    t=np.deg2rad(phi); u=(xx-ax)*np.cos(t)-(yy-ay)*np.sin(t); v=(xx-ax)*np.sin(t)+(yy-ay)*np.cos(t)
    z=pink(f)&(np.abs(u)<nw/2-1)&(v>-14)&(v<down); z=nd.binary_closing(np.pad(z,6),iterations=2)[6:-6,6:-6]; lab,n=nd.label(z)
    if not n: return z,v
    c=lab[(np.abs(u)<nw/2)&(np.abs(v)<3)]; c=c[c>0]; z=lab==(np.bincount(c).argmax() if len(c) else 1)
    return nd.binary_fill_holes(z),v

def ringfill(f,cx,cy,rad,k=.04,bl=None):
    """원형으로 지운 자리를 바깥 배경색으로 채움. 머리카락·피부·반짝이는 끌어오지 않고 양옆 배경색으로 잇고, 머리카락 끝은 직선으로 마감"""
    n=1080; th=np.arange(n)*2*np.pi/n; g=lambda r:cv2.remap(f.astype(np.float32),(cx+np.cos(th)*r)[None].astype(np.float32),(cy+np.sin(th)*r)[None].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    B=np.mean([g(rad+j) for j in(1,2,3)],0); l=B@np.array([.3,.59,.11]); left=np.cos(th)<.1
    bad=(l<202)&left | (B[:,2]-B[:,1]>-16)&(np.sin(th)<-.3) | (B[:,2]-B[:,1]>4)&(l>120) | left&(B[:,0]-B[:,1]>35)&(B[:,1]-B[:,2]>25)
    if bl is not None: bad|=np.abs(np.mod(th-np.arctan2(bl[1]-cy,bl[0]-cx)+np.pi,2*np.pi)-np.pi)<np.arctan((bl[2]+6)/np.hypot(bl[0]-cx,bl[1]-cy))
    dn=np.abs(np.mod(th-np.pi/2+np.pi,2*np.pi)-np.pi)<.62
    hair=nd.binary_closing(np.r_[bad&left&(l<150)]*3,iterations=12)[n:2*n] if 0 else nd.binary_closing(np.tile(bad&left&(l<150),3),iterations=12)[n:2*n]
    bad=nd.binary_dilation(np.tile(bad|dn,3),iterations=12)[n:2*n]; idx=np.arange(n); ok=~bad
    P=np.stack([np.interp(idx,np.r_[idx[ok]-n,idx[ok],idx[ok]+n],np.tile(B[ok,c],3)) for c in range(3)],1); P=nd.gaussian_filter1d(P,6,axis=0,mode='wrap')
    r=np.hypot(xx-cx,yy-cy); a=np.mod(np.arctan2(yy-cy,xx-cx),2*np.pi)/(2*np.pi)*n; w=np.where(r<rad+2)
    A=a[w]; o=f.astype(np.float32).copy(); q=rad+2+(rad+2-r[w])*k; ang=A/n*2*np.pi
    X_,Y_=[np.pad(v.astype(np.float32),(0,-len(v)%400)).reshape(-1,400) for v in(cx+np.cos(ang)*q,cy+np.sin(ang)*q)]; tex=cv2.remap(f.astype(np.float32),X_,Y_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)[:len(ang)]
    fl=np.stack([np.interp(A,np.arange(n+1),np.r_[P[:,c],P[:1,c]]) for c in range(3)],1); bw=np.interp(A,np.arange(n+1),np.r_[nd.gaussian_filter1d(bad.astype(float),3,mode='wrap'),bad[0]])[:,None]; o[w]=tex*(1-bw)+fl*bw
    lab,m=nd.label(hair)      # 머리카락 구간: 호와 현 사이만 머리카락으로
    for j in range(1,m+1):
        z=np.where(lab==j)[0]
        if len(z)<8: continue
        t=th[[z[0],z[-1]]]; pts=[(cx+np.cos(v)*(rad+3),cy+np.sin(v)*(rad+3)) for v in np.linspace(t[0],t[1],24)]; M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[np.round(np.array(pts)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        h_=np.median(B[z][l[z]<100],0) if (l[z]<100).any() else B[z].mean(0); M=(M/255.)[...,None]*(r<rad+2)[...,None]; o=o*(1-M)+h_*M
    return o

def bulb(f,cx,cy,rad):
    """드라이기 뒤에 반쯤 가려진 전구의 원(중심, 반지름)을 주황 테두리로 찾음"""
    a=f.astype(int); e=(a[...,0]-a[...,2]>85)&(a[...,0]>215)&(a[...,1]>165)&(np.hypot(xx-cx,yy-cy)>rad+1)&(xx>cx+60)&(xx<cx+rad+62)&(np.abs(yy-cy)<60); pts=np.argwhere(e)[:,::-1].astype(float)
    if len(pts)<15: return None
    best=(0,)
    for r in range(18,30,1):
        for bx in range(int(cx+rad)-16,int(cx+rad)+36,2):
            for by in range(int(cy)-40,int(cy)+41,2):
                s=(np.abs(np.hypot(pts[:,0]-bx,pts[:,1]-by)-r)<1.3).sum()/r**.5
                if s>best[0]: best=(s,bx,by,r)
    return best
