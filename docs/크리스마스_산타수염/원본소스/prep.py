from PIL import Image, ImageDraw, ImageFilter
import numpy as np
im=Image.open('gen/a2.png').convert('RGB'); S=4
b=(400,1190,490,1300); c=im.crop(b).resize((90*S,110*S),Image.LANCZOS); f=lambda P:[((x-b[0])*S,(y-b[1])*S) for x,y in P]
col=tuple(int(v) for v in np.median(np.asarray(im.crop((445,1282,462,1292))).reshape(-1,3),0)); print(col)
lay=c.copy(); d=ImageDraw.Draw(lay)
d.polygon(f([(421,1233),(436,1226),(455,1220),(468,1212),(470,1230),(468,1262),(462,1280),(448,1280),(432,1272),(424,1258)]),fill=col)
d.line(f([(416,1229),(424,1229),(438,1224),(454,1218),(470,1207)]),fill=(14,10,14),width=4*S,joint='curve')
d.line(f([(416,1229),(421,1243),(424,1254)]),fill=(14,10,14),width=3*S,joint='curve')
im.paste(lay.resize((90,110),Image.LANCZOS),b[:2]); im.save('gen/b2.png')
o=Image.new('RGB',(1200,600))
for k,f_ in enumerate(('a2','b2')): o.paste(Image.open(f'gen/{f_}.png').convert('RGB').crop((260,1020,680,1440)).resize((600,600)),(k*600,0))
o.save('v.png')
