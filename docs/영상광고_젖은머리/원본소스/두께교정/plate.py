"""남자 장면 배경 복원: 매끄러운 보간(라플라스) + 아래쪽 같은 전구 복사 + 머리카락 옆선 마감"""
from dry import *
import scipy.sparse as sps, scipy.sparse.linalg as sla
LUM=np.array([.3,.59,.11],np.float32)
def harmonic(f,U,K):
    """U(채울 곳)를 K(깨끗한 배경)만 이어받아 채움. K도 U도 아닌 곳(머리카락·테두리)은 영향 없음"""
    ys,xs=np.where(U); y0,y1,x0,x1=max(ys.min()-3,0),min(ys.max()+4,H),max(xs.min()-3,0),min(xs.max()+4,W); u=U[y0:y1,x0:x1]; k=K[y0:y1,x0:x1]&~u; g=f[y0:y1,x0:x1]
    n=int(u.sum()); idx=-np.ones(u.shape,int); idx[u]=np.arange(n); dg=np.zeros(n); b=np.zeros((n,3)); R,C=[],[]
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        i2=np.roll(idx,(-dy,-dx),(0,1)); k2=np.roll(k,(-dy,-dx),(0,1)); g2=np.roll(g,(-dy,-dx),(0,1)); a=u&(i2>=0); R.append(idx[a]); C.append(i2[a]); np.add.at(dg,idx[a],1); a=u&k2; np.add.at(dg,idx[a],1); np.add.at(b,idx[a],g2[a])
    R,C=np.concatenate(R),np.concatenate(C); A=sps.csc_matrix((-np.ones(len(R)),(R,C)),(n,n))+sps.diags(dg+1e-6); s=sla.splu(A.tocsc()); o=f.copy(); z=np.stack([s.solve(b[:,c]) for c in range(3)],1); o[y0:y1,x0:x1][u]=z; return o
def lower(i): return np.array([np.interp(i,[0,12,24,36,46],v) for v in([543,571,592,612,631],[525,510,505,501,499],[19,21,22,22.5,23],[22,24,25,26,27])])
def upper(F,i):
    """위 전구 중심 = 아래 전구 오른쪽 꼭지 무늬가 가장 잘 맞는 자리"""
    x,y,rx,ry=lower(i); x,y=int(round(x)),int(round(y)); g=F[i].astype(np.float32); T=g[y-22:y+23,x+int(rx)-6:x+int(rx)+9]; oy=np.interp(i,[0,12,24,36,46],[-125,-135,-141,-144,-149]); px,py=x-33,int(round(y+oy)); S_=g[py-22-7:py+23+7,px+int(rx)-6-7:px+int(rx)+9+7]
    r=cv2.matchTemplate(S_,T,cv2.TM_SQDIFF); v=np.unravel_index(np.argmin(r),r.shape); return px-7+v[1]-x,py-7+v[0]-y
def hairedge(f,o,cx,cy,rad,m):
    n=1080; th=np.arange(n)*2*np.pi/n; s=lambda r:cv2.remap(f,(cx+np.cos(th)*r)[None].astype(np.float32),(cy+np.sin(th)*r)[None].astype(np.float32),cv2.INTER_LINEAR)[0]
    l=np.mean([s(rad+j) for j in(1,2,3)],0)@LUM; h=nd.binary_closing(np.tile((l<110)&(np.cos(th)<-.2),3),iterations=14)[n:2*n]; lab,c=nd.label(h); info=[]
    for j in range(1,c+1):
        z=np.where(lab==j)[0]
        if len(z)<14: continue
        t0,t1=th[z[0]],th[z[-1]]; P0,P1=[np.array([cx+np.cos(t)*(rad+2),cy+np.sin(t)*(rad+2)]) for t in(t0,t1)]; L_=np.hypot(*(P1-P0)); nrm=np.array([-(P1-P0)[1],(P1-P0)[0]])/L_; nrm*=np.sign(nrm[0]) or 1
        q=np.linspace(0,1,40)[:,None]; cv=P0+(P1-P0)*q+nrm*(4*q*(1-q))*min(7,L_*.07); arc=np.array([(cx+np.cos(t)*(rad+5),cy+np.sin(t)*(rad+5)) for t in np.linspace(t1,t0,40)])
        M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[np.round(np.r_[cv,arc]*16).astype(np.int32)],255,cv2.LINE_AA,4); M=(M/255.)*m; ln=np.zeros((H,W),np.uint8); cv2.polylines(ln,[np.round(cv*16).astype(np.int32)],False,255,2,cv2.LINE_AA,4); ln=(ln/255.)*nd.gaussian_filter(grow(m,1).astype(float),.8)
        r=np.hypot(xx-cx,yy-cy); q2=np.maximum(2*(rad+4)-r,1)/np.maximum(r,1); tx=cv2.remap(f,(cx+(xx-cx)*q2).astype(np.float32),(cy+(yy-cy)*q2).astype(np.float32),cv2.INTER_LINEAR)   # 바로 옆 머릿결을 접어 넣어 이어지게
        flat=np.median(f[(r>rad+3)&(r<rad+22)&(xx<cx)&(f@LUM<75)],0); wt=nd.gaussian_filter(((tx@LUM)<125).astype(np.float32),1.2)[...,None]; wt=np.clip(wt*2-1,0,1); tx=tx*wt+flat*(1-wt); o=o*(1-M[...,None])+tx*M[...,None]; o=o*(1-ln[...,None])+np.array([22,20,26])*ln[...,None]; info.append((round(L_),))
    return o,info
def plate(F,i,cx,cy,rad,m,off):
    f=F[i].astype(np.float32); l=f@LUM; r,g,b=f[...,0],f[...,1],f[...,2]; dist=np.hypot(xx-cx,yy-cy); ux,uy=lower(i)[:2]+off; rx,ry=lower(i)[2:]
    near=(xx>cx+30)&(dist>rad-10)&~grow(l<150,4)&~grow(big(pink(F[i])&(dist<rad)),3); m=m&~near      # 오른쪽은 원본 테두리·전구를 외곽선 바로 옆까지 살림
    hair=grow(l<150,4); s0=(b-g>-17)&(l>165)&~hair&(yy<cy-62)&(xx>cx-125)&(xx<lower(i)[0]-48); lab,c=nd.label(nd.binary_opening(s0,iterations=1)|(s0&m)); star=np.zeros((H,W),bool)
    for j in range(1,c+1):      # 드라이기에 걸친 작은 별은 통째로 지움(반만 남지 않게)
        z=lab==j
        if z.sum()>12 and dist[z&~m].min(initial=999)<rad+14 and dist[z].max()<rad+75: star|=z
    star=grow(star,6)&~hair&(xx<lower(i)[0]-42); U=m|star
    wm=(r-g>26)&(l>95); lab,c=nd.label(wm&~m); sz=np.bincount(lab.ravel()); sp=grow((lab>0)&(sz[lab]<110)&(dist<rad+16)&(xx<cx)&(yy>cy-5),1)&~m      # 머리카락 옆에 남은 거울 테두리 부스러기
    if sp.any(): f=f.copy(); f[sp]=np.stack([nd.median_filter(np.where(sp,20,f[...,c_])[300:520,280:460],9) for c_ in range(3)],-1)[sp[300:520,280:460]] if not (sp&~((yy>=300)&(yy<520)&(xx>=280)&(xx<460))).any() else f[sp]
    e=np.hypot((xx-ux)/(rx+4),(yy-uy)/(ry+4)); dirty=(l<196)|(r-g>30)|(b-g>-2)&(yy<cy-40)|(e<1); K=~grow(dirty|U,3)&~U; K&=dist<rad+80
    U2=U|(grow(U,8)&~K&~grow((l<185)|(r-g>34),2)&(e>1)); o=harmonic(f,U2,K)
    q=np.hypot((xx-ux)/rx,(yy-uy)/ry)*rx-rx; gl=(.85*np.exp(-np.maximum(q,0)/15))[...,None]; o=np.where(U2[...,None],o*(1-gl)+np.array([253,247,206])*gl,o)
    sh=np.float32([[1,0,off[0]],[0,1,off[1]]]); cp=cv2.warpAffine(f,sh,(W,H)); a=np.clip(2.2-q,0,1)[...,None]; o=np.where(U2[...,None],o*(1-a)+cp*a,o)
    keep=(U2|sp)&~m; o,info=hairedge(f,o,cx,cy,rad,m&(xx<cx)); return o,keep,m
