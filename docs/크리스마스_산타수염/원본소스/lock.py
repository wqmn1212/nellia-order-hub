# keep the dryer exactly as drawn: composite the still over the animated frames
from PIL import Image, ImageDraw, ImageFilter
import glob,os
W,H=1080,1936
A=Image.open('gen/a3.png').convert('RGB').resize((W,H),Image.LANCZOS); B=Image.open('gen/b5.png').convert('RGB').resize((W,H),Image.LANCZOS)
m2=Image.new('L',(W,H),0); ImageDraw.Draw(m2).polygon([(538,380),(536,700),(596,850),(668,1010),(742,1240),(800,1480),(870,1936),(1080,1936),(1080,380)],fill=255); m2=m2.filter(ImageFilter.GaussianBlur(4))
m4=Image.new('L',(W,H),0); d=ImageDraw.Draw(m4); d.ellipse((69,580,205,716),fill=255); d.rectangle((106,690,174,1012),fill=255); m4=m4.filter(ImageFilter.GaussianBlur(2.5))
for k,st,m in ((2,A,m2),(4,B,m4)):
    os.makedirs(f'lk{k}',exist_ok=True)
    for f in sorted(glob.glob(f'fr{k}/*.png')):
        im=Image.open(f).convert('RGB').filter(ImageFilter.UnsharpMask(2.2,55,2)); im.paste(st,(0,0),m); im.save(f'lk{k}/'+os.path.basename(f),compress_level=1)
o=Image.new('RGB',(2000,1780))
for i,n in enumerate((12,30,48,60,72)):
    o.paste(Image.open(f'lk2/{n:03d}.png').crop((330,380,1080,1720)).resize((400,715)),(i*400,0)); o.paste(Image.open(f'lk4/{n:03d}.png').crop((0,500,600,2076)).resize((400,1050)),(i*400,720))
o.save('v.jpg',quality=92)
