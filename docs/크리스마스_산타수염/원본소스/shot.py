# shot.py <n>  one reel shot: frames + slow push-in + captions -> lossless segment
import sys,subprocess as sp
from PIL import Image
n=int(sys.argv[1]); W,H=1080,1920
# id: (frame dir, first global frame, count, source first, source last, zoom start, zoom end, focus x,y, captions[(png, from, to)])
S={1:('lk1',0,86,1,73,1.0,1.07,.5,.35,[('a1',2,26),('a2',26,84)]),
   2:('lk2',86,59,2,60,1.0,1.05,.5,.36,[('b',4,57)]),
   3:('lk3',145,64,1,66,1.12,1.02,.45,.45,[('c',5,60)]),
   4:('lk4',209,62,6,70,1.0,1.045,.35,.4,[('d1',3,30),('d2',32,60)]),
   5:('lk5',271,62,8,72,1.0,1.05,.5,.45,[('e',5,60)]),
   6:('lk6',333,62,1,73,1.0,1.04,.45,.4,[('f',4,60)]),
   7:('lk7',395,55,1,64,1.0,1.03,.5,.4,[('g',4,53)]),
   8:('pk',450,112,1,112,1,1,.5,.5,[])}
d,g0,N,a,b,z0,z1,fx,fy,C=S[n]
cap={c:Image.open(f'card/cap_{c}.png') for c,_,_ in C}; cb={c:i.getbbox() for c,i in cap.items()}
ff=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-qp','6','-preset','ultrafast','-pix_fmt','yuv444p',f'seg{n}.mp4'],stdin=sp.PIPE)
for i in range(N):
    k=min(b,a+int(i*(b-a+1)/N)); im=Image.open(f'{d}/{k:03d}.'+('jpg' if n==8 else 'png')).convert('RGB')
    if n!=8:
        z=z0+(z1-z0)*i/(N-1); jx=jy=0
        if n==3: jx=[0,5,-4,3,-5,2][i%6]*max(.35,1-i/40); jy=[3,-4,2,-3,4,0][i%6]*max(.35,1-i/40)
        w,h=im.width/z,W*0+H/z; x=min(max((im.width-w)*fx+jx,0),im.width-w); y=min(max((im.height-h)*fy+jy,0),im.height-h)
        im=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
        for c,s,e in C:
            if s<=i<e:
                u=i-s; q=min(1,(u+1)/3)*min(1,(e-i)/2); m=1+.14*max(0,1-u/3) if not(c=='a2') else 1; q=1 if c=='a2' and e-i>2 else q
                x0,y0,x1,y1=cb[c]; t=cap[c].crop(cb[c]); w2,h2=int(t.width*m),int(t.height*m); t=t.resize((w2,h2),Image.BICUBIC) if m!=1 else t
                if q<1: t.putalpha(t.getchannel('A').point(lambda v:int(v*q)))
                dx=dy=0
                if c=='c': dx,dy=[0,4,-3,2,-4,3][i%6],[2,-3,3,-2,0,-4][i%6]
                im.paste(t,(int((x0+x1)/2-w2/2+dx),int((y0+y1)/2-h2/2+dy)),t)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
