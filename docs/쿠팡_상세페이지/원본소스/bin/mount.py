# 벽걸이 거치대(지름 63mm, 두께 6mm)를 실물 비율로 맞춘다. 크롬 링(약 61mm)과 거의 같은 크기, 머리 뒤에 바짝 붙은 모양.
import sys, numpy as np, cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator, UnivariateSpline
# head: 머리 왼쪽 윤곽(x,y) / cy: 거치대 중심 y / top,bot: 지금 거치대 위아래 / L: 지금 왼쪽 끝 / h: 새 높이 / p: 머리 밖으로 보이는 폭
C=dict(
 hero=dict(head=[(363,943.5),(327,949),(301,961),(278,979),(263,994),(250,1015),(240,1040),(234,1061),(232,1081),(232.5,1100),(237,1123),(245.5,1146),(256,1164.5),(268.5,1182.5),(281.5,1202),(290.5,1225),(295.5,1248)],top=983,bot=1181,L=201,cy=1083,h=187,p=20),
 skin=dict(head=[(480,933),(449,935.6),(433,940),(420,945.4),(410,951.7),(400,960),(388.5,971.5),(377,985),(367,1000),(359,1020),(352.5,1044),(349.5,1070),(352,1095),(359,1118),(371,1141),(386,1163),(398,1184),(405,1205),(410,1228),(411.5,1245),(412,1275),(412.5,1320)],top=951,bot=1195,L=307.5,cy=1071,h=181,p=18,ell=(40,60),sh=1.5),
 coffee=dict(head=[(436,627.5),(410,632),(390,641),(370,654),(354,669),(341,685),(331,706),(325,727),(323,750),(324.5,770),(330,792),(339,813),(351,833),(363,848),(370,862),(374,880)],top=664,bot=831,L=290,cy=750,h=168,p=18),
 brush=dict(head=[(390,712.5),(350,718),(325,727),(303,739),(283,755),(267,775),(255,800),(247,828),(245,852),(247,877),(253,902),(264,927),(278,948),(290,963),(299,985),(306,1010)],top=757,bot=960,L=211,cy=858.5,h=209,p=23))
def snap(g,x,y,w):  # 행 y에서 x 근처 가장 강한 가로 경계
    a=int(round(x-w)); r=np.abs(g[int(y),a:int(round(x+w))+1]); k=r*np.exp(-((np.arange(len(r))-w)/w)**2); return a+(k*np.arange(len(r))).sum()/max(k.sum(),1e-6), r.max()
def fix(n,src,dst,dbg=None):
    c=C[n]; im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); H,W=im.shape[:2]
    hp=np.array(sorted(c['head'],key=lambda t:t[1])); hx=PchipInterpolator(hp[:,1],hp[:,0]); y0,y1=int(hp[0,1])+1,int(hp[-1,1])-1
    lum=cv2.GaussianBlur(im.mean(2),(0,0),.8); gx=cv2.Sobel(lum,cv2.CV_32F,1,0,ksize=3)
    # 머리 윤곽을 실제 경계에 맞춤
    ys=np.arange(int(hp[2,1]),y1); xs=[]; ws=[]
    for y in ys: s,m=snap(gx,float(hx(y)),y,3); xs.append(s); ws.append(min(m,30)+2)
    sp=UnivariateSpline(ys,xs,w=np.array(ws)/20,s=len(ys)*.12); HX=lambda y: np.where(y>=ys[0],sp(np.clip(y,ys[0],ys[-1])),hx(np.clip(y,hp[0,1],hp[-1,1])))
    # 지금 거치대 왼쪽 윤곽: 초타원 -> 경계 맞춤
    cy=(c['top']+c['bot'])/2; b=(c['bot']-c['top'])/2; Y=np.arange(c['top']+4,c['bot']-3); a0=b*.7
    ox=lambda y,a,e: c['L']+a*(1-(1-np.clip(np.abs((y-cy)/b),0,1)**e)**(1/e))
    best=min(((-(sum(abs(gx[int(y),int(round(ox(y,a,e)))]) for y in Y[::2] if ox(y,a,e)<HX(y)-6)),a,e) for a in np.arange(a0*.6,a0*1.35,2) for e in (2.,2.15,2.3,2.5)))
    _,a,e=best; OL=lambda y: ox(y,a,e)
    # 새 윤곽
    k=(c['h']/2)/b; NL0=float(HX(cy))-c['p']; ncy=c['cy']; toold=lambda y: cy+(y-ncy)/k
    NL=lambda y: NL0+(OL(toold(y))-c['L'])*k
    X0,X1=int(c['L'])-90,int(hp[:,0].max())+10; Y0,Y1=int(c['top'])-70,min(int(c['bot'])+110,y1)
    yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); hxr=HX(yy[:,0].astype(float)); hxr=np.where(yy[:,0]<hp[0,1],1e4,hxr); HXm=hxr[:,None]
    crop=im[Y0:Y1,X0:X1]; head=np.clip(xx-HXm+.5,0,1)
    g=c.get('g',16); inb=(yy>c['top']-g*.6)&(yy<c['bot']+c.get('gb',g)); yo=np.clip(yy[:,0],c['top'],c['bot']).astype(float); olr=OL(yo)
    old=inb&(xx>olr[:,None]-g)&(xx<HXm)     # 지울 영역
    if 'ell' in c:
        ex,ey=c['ell']; ela=np.sqrt(np.maximum(0,1-((yy-cy)/(b+ey))**2)); elx=c['L']+a-(a+ex)*ela; inb=np.abs(yy-cy)<b+ey; old=inb&(xx>elx)&(xx<HXm); zone=inb&(xx>elx-6)
    else: zone=inb&(xx>olr[:,None]-g-18)
    pad=(xx>HXm-3)                          # 머리 가장자리는 벽 표본에서 제외
    wall=(~old&~pad).astype(np.float32)
    f=np.zeros_like(crop); wsum=np.zeros(wall.shape,np.float32)
    for s in (5,10,20,36):
        w=cv2.GaussianBlur(wall,(0,0),s); v=cv2.GaussianBlur(crop*wall[...,None],(0,0),s)/np.maximum(w,1e-5)[...,None]
        r=np.clip(w*6,0,1)*(1-wsum); f+=v*r[...,None]; wsum+=r
    f/=np.maximum(wsum,1e-5)[...,None]; f=cv2.GaussianBlur(f,(0,0),4)
    hi=im-cv2.GaussianBlur(im,(0,0),6); sh=78; tex=hi[Y0:Y1,max(X0-sh,0):max(X0-sh,0)+(X1-X0)]; tex=np.clip(tex,-7,7)
    m=cv2.GaussianBlur((old|(pad&inb)).astype(np.float32),(0,0),6 if 'ell' in c else 1.8)[...,None]; base=crop*(1-m)+(f+tex)*m
    # 새 거치대: 원래 픽셀을 새 윤곽으로 옮김
    ny=yy[:,0].astype(float); on=np.abs((ny-ncy)/(c['h']/2))<1; oy=toold(ny); nlr=np.where(on,NL(ny),1e4)
    wold=float(HX(cy)-c['L']); kx=wold/c['p']
    sx=OL(np.clip(oy,c['top']+1,c['bot']-1))[:,None]+(xx-nlr[:,None])*kx; lim=HX(np.clip(oy,hp[0,1],hp[-1,1]))[:,None]-1.5
    sx=np.minimum(sx,lim); sy=np.repeat(np.clip(oy,c['top']+2,c['bot']-2)[:,None],xx.shape[1],1)
    pre=cv2.GaussianBlur(im,(0,0),max(.01,(kx-1)*.35)) if kx>1.3 else im
    mt=cv2.remap(pre,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC)
    # 바깥 윤곽 알파(위아래 끝은 타원으로 닫힘)
    S=6; my,mx=np.mgrid[0:(Y1-Y0)*S,0:(X1-X0)*S].astype(np.float32); my=(my+.5)/S+Y0-.5; mx=(mx+.5)/S+X0-.5; ry=my[:,0].astype(float); n_in=np.abs((ry-ncy)/(c['h']/2))<.999; nl=np.where(n_in,NL(ry),1e4)
    al=cv2.resize((mx>=nl[:,None]).astype(np.float32),(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA)
    hl=np.where(ry<hp[0,1],1e4,HX(ry)); head=cv2.resize((mx>=hl[:,None]).astype(np.float32),(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA)
    # 벽에 떨어지는 얇은 그림자
    d=al.copy(); s1=cv2.GaussianBlur(d,(0,0),2.2); s2=cv2.GaussianBlur(np.roll(np.roll(d,-5,1),9,0),(0,0),9)
    shd=1-np.clip(.16*s1+.20*c.get('sh',1)*s2,0,.4); tint=np.stack([shd**.62,shd,shd**1.02],-1); o=base*tint
    o=o*(1-al[...,None])+mt*al[...,None]; o=o*(1-head[...,None])+crop*head[...,None]
    # 손대지 않은 곳은 원본 유지
    keep=cv2.GaussianBlur(zone.astype(np.float32),(0,0),6)[...,None]; o=crop*(1-keep)+o*keep; o=o*(1-head[...,None])+crop*head[...,None]
    out=im.copy(); out[Y0:Y1,X0:X1]=o; Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(dst,quality=95,subsampling=0)
    print(n,'a,e',round(a,1),e,'높이',c['bot']-c['top'],'->',c['h'],'돌출',round(wold,1),'->',c['p'])
    if dbg:
        v=im.copy()
        for y in range(y0,y1):
            v[y,int(round(float(HX(y))))]=(0,255,0)
            if c['top']<y<c['bot']: v[y,int(round(float(OL(y))))]=(0,0,255)
            if abs((y-ncy)/(c['h']/2))<1: v[y,int(round(float(NL(y))))]=(255,255,0)
        Image.fromarray(v.astype(np.uint8)).save(dbg)
if __name__=='__main__':
    for n in (sys.argv[1:] or C): fix(n,f'old/r3/{n}.jpg',f'img/{n}.jpg',f'sheet/dbg_{n}.png')
