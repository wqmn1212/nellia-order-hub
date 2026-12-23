import glob,subprocess
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S=1080; seq=[]
bgs={'09':(251,239,242),'12':(251,239,242),'16':(251,239,242),'17':(251,239,242),'24':(251,239,242),'31':(251,239,242),'14':(20,9,13),'15':(20,9,13),'22':(20,9,13),'20':(255,255,255),'18':(255,255,255)}
def card(p,y,h):
    i=Image.open(p).convert('RGB'); w=i.width; return i.crop((0,y,w,y+h)).resize((S,round(h*S/w)),Image.LANCZOS)
hero=card('hi/gif/05.png',900,1720)
def fit(f,bg):
    i=Image.open(f); k=min(S/i.width,S/i.height); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); o=Image.new('RGB',(S,S),bg); o.paste(i,((S-i.width)//2,(S-i.height)//2)); return o
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{S}x{S}','-r','11','-i','-','-r','30','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','pack/넬리아_상세페이지/쿠팡/상품영상_1080x1080.mp4'],stdin=subprocess.PIPE)
n=0
for _ in range(20): p.stdin.write(hero.tobytes()); n+=1
with ThreadPoolExecutor(4) as e:
    for k in ('09','12','14','15','16','17','18','20','22','24','31'):
        for im in e.map(lambda f:fit(f,bgs[k]),sorted(glob.glob(f'out/frames/{k}/*.jpg'))): p.stdin.write(im.tobytes()); n+=1
p.stdin.close(); p.wait(); print(n/11,'s')
