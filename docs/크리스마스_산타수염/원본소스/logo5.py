# replace the garbled lettering on the wall dryer (panel 5) with the real logo
from PIL import Image, ImageFilter
import numpy as np
im=np.asarray(Image.open('gen/a5.png').convert('RGB')).astype(float)
x0,y0=150,1080
# erase: rows y=1155..1223, columns x=204..232 <- linear blend between clean columns on both sides
for y in range(1153,1224):
    L=im[y,199:203].mean(0); R=im[y,232:235].mean(0)
    for x in range(203,232):
        t=(x-202)/30; im[y,x]=L*(1-t)+R*t
base=Image.fromarray(im.clip(0,255).astype('uint8')); S=8
lg=Image.open('/home/user/nellia-order-hub/docs/영상광고_젖은머리/원본소스/로고/logo_ink.png').convert('RGBA'); lg=lg.crop(lg.getbbox())
L=64; W=int(L*lg.height/lg.width*0.88)
lg=lg.resize((L*S,W*S),Image.LANCZOS).rotate(-90,expand=True)
lay=Image.new('RGBA',(170*S,210*S),(0,0,0,0)); cx,cy=(217.5-x0)*S,(1189-y0)*S
lay.alpha_composite(lg,(int(cx-lg.width/2),int(cy-lg.height/2)))
lay=lay.resize((170,210),Image.LANCZOS); a=np.asarray(lay).astype(float); al=a[...,3:]/255*0.93
r=im[y0:y0+210,x0:x0+170]; ink=np.array([44,24,34.]); r[:]=r*(1-al)+ink*al
Image.fromarray(im.clip(0,255).astype('uint8')).save('gen/b5.png')
c=Image.open('gen/b5.png').crop((150,1080,320,1290)); c.resize((850,1050),Image.LANCZOS).save('v5.png')
