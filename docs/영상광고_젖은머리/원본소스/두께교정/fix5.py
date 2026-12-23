import sys; sys.path.insert(0,'bin'); from dry import *
O=load('dl/s5.mp4'); F=load('dl/s5f.mp4'); G=F.copy()
d=np.array([(np.abs(O[i].astype(int)-F[i]).max(2)>25)[250:440].sum() for i in range(len(F))]); u=np.where(d>3000)[0]; print('flipped',u[0],u[-1],np.where(np.diff(u)>1)[0],[ (u[k],u[k+1]) for k in np.where(np.diff(u)>1)[0]])
# (1) "다음." 24프레임까지: 자기 배경을 끌어와 채움
q=F[14].copy(); body=np.median(q[745:760,165:190].reshape(-1,3),0); hist=[]; nc=np.median(q[866:872,186:196].reshape(-1,3),0)
for i in range(3,27):
    f=F[i].astype(np.float32); dx,dy=track(F[i],q,(158,204,850,930),40); ax,ay=181+dx,846+dy
    nx,nw=neckfit(f,ax,ay,22); hist.append((nx-ax,nw)); nx=ax+np.median([h[0] for h in hist[-5:]]); nw=np.median([h[1] for h in hist[-5:]])
    n_=pink(F[i])&(np.abs(xx-ax)<44)&(yy>ay-34)&(yy<ay+3); lab,_=nd.label(n_); n_=lab==lab[int(ay)-3,int(ax)]
    m=(np.hypot(xx-(ax-4.5),yy-(ay-50))<65.5)|nd.binary_dilation(nd.binary_fill_holes(n_),iterations=4); m&=yy<ay+3
    bg=radial(f,ax-4.5,ay-50,m,.03,2,(ay-14,ay+3)); e=(nd.gaussian_filter(m.astype(np.float32),1)*np.clip(ay+2-yy,0,1))[...,None]
    na,v=neckarea(F[i],nx,ay,nw,45); o=sprite(nx,ay,.35,.5,True,body,neck=nw/(128*.35),neckcol=nc); al=o[1]*np.maximum(np.clip(ay+3-yy,0,1),nd.gaussian_filter(na.astype(np.float32),.6))[...,None]
    g=f*(1-e)+bg*e; Y=int(round(ay)); xl,xr=int(nx-nw/2),int(nx+nw/2)+1   # 목 옆 틈을 위로 자연스럽게 이음
    for x0_,x1_,on in((xl-16,xl+2,(F[i][Y+12,xl-22]@np.array([.3,.59,.11]))<90),(xr-2,xr+17,True)):
        if on: mk=(m|(yy>Y+1))[Y-26:Y+9,x0_:x1_,None]; g[Y-26:Y+9,x0_:x1_]=np.where(mk,f[Y+12,x0_:x1_][None],g[Y-26:Y+9,x0_:x1_])
    G[i]=(g*(1-al)+np.minimum(o[0]/np.maximum(o[1],1e-3),255)*al).clip(0,255).astype(np.uint8); print(i,round(dx,1),round(dy,1),round(nx-ax,1),nw,end=' | ')
print()
# (2) 두 사람 말리기: 뒤집기 전/후 화면을 합쳐 진짜 배경을 되살리고 헤드를 새로 얹음
def omask(q,sx,sy,box):
    x0,x1=box; p=pink(q)&(xx>x0)&(xx<x1)&(yy>270)&(yy<446); p=nd.binary_opening(p,iterations=2); p=big(p)
    c=np.argwhere(p&(yy<=398))[:,::-1].astype(np.int32); h=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(h,cv2.convexHull(c),1); return grow(p|(h>0),8)
def two(a,b,ref,tbox,ax0,ay0,s,phi,mirror,seed,box,sgn,nw):
    q=O[ref]; c0=(555,575) if sgn>0 else (140,165); body=np.median(F[ref][310:330,c0[0]:c0[1]].reshape(-1,3),0); OM0=omask(q,*seed,box).astype(np.float32)
    qx=np.arange(int(ax0)-30,int(ax0)+31); L=q[438:470,qx[0]:qx[-1]+1]@np.array([.3,.59,.11]); ht=438+np.argmax(L<110,0); ht=np.where((L<110).any(0),ht,447); ht=nd.median_filter(ht[8:-8],5); ht=np.r_[[ht[0]]*8,ht,[ht[-1]]*8]; print('hand',ht[::6])
    for i in range(a,b):
        o,f=O[i].astype(np.float32),F[i].astype(np.float32); dx,dy=track(O[i],q,tbox,25); ax,ay=ax0+dx,ay0+dy
        cy=ay-(NY-CY)*s; tp=cv2.warpAffine(F[60 if sgn>0 else 108].astype(np.float32),np.float32([[1,0,dx],[0,1,dy]]),(W,H)); f=np.where(((yy<cy-37)&(yy>240)&(np.abs(xx-ax)<120))[...,None],tp,f)   # 바람선에 끊긴 거울 테두리 복원
        cx=ax-np.sin(np.deg2rad(phi))*(NY-CY)*s; hy=hand_y+dy
        OM=cv2.warpAffine(OM0,np.float32([[1,0,dx],[0,1,dy]]),(W,H))>.5
        side=(sgn*(xx-cx)>0); useO=(~OM)&(side|(yy<cy-50))|(yy>=hy); base=np.where(useO[...,None],o,f)
        z=(OM&side&(yy<hy))|(grow(pink(f.astype(np.uint8))&(np.hypot(xx-cx,yy-cy)<130)&~side,7)&(yy<hy)&~useO)|(np.hypot(xx-cx,yy-cy)<50)|((np.abs(xx-ax)<nw/2+4)&(yy>ay-10)&(yy<hy))
        lim=np.interp(np.arange(W),qx+dx,ht+dy)[None]; z&=(yy<lim-.5); bg=radial(base,cx,cy,z,.12,2,(ay-6,hy)); e=(nd.gaussian_filter(z.astype(np.float32),.8)*np.clip(lim-yy,0,1))[...,None]; g=np.where(z[...,None],bg,base)
        sp_=sprite(ax,ay,s,phi,mirror,body,neck=nw/(128*s))
        keep=np.clip(lim-yy,0,1).astype(np.float32)[...,None]
        al=sp_[1]*keep; g=g*(1-al)+np.minimum(sp_[0],255*sp_[1])*keep
        G[i]=g.clip(0,255).astype(np.uint8)
hand_y=447
for n,r in(('A',63),('B',102)):
    for y in(436,440,444): print(n,y,neckfit(O[r].astype(float),557 if n=='A' else 205,y-1,26,(0,2)))
if 1:
    two(33,75,63,(530,600,450,530),559.5,421,.43,3,True,(590,360),(400,640),1,53); two(85,119,102,(170,240,455,530),205.5,421,.43,-4,False,(180,360),(120,340),-1,53)
G[75:79]=G[74]; G[83]=G[82]; G[84]=G[86]; G[85]=G[86]   # 지나가는 순간에 남은 통 모양 2프레임 제거
save(G,'dl/s5n.mp4','dl/s5.mp4')
