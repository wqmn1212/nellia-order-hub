# keep only the front brim: cut the opening below the brim line so the hat sits on the round head
from PIL import Image, ImageDraw
import numpy as np
im=Image.open('card/hat.png').convert('RGBA'); W,H=im.size; s=W/600
mk=im.convert('RGB'); ImageDraw.floodfill(mk,(int(240*s),int(355*s)),(1,254,3),thresh=70)
hole=(abs(np.asarray(mk).astype(int)-np.array([1,254,3])).sum(2)<3)
xs=np.arange(int(50*s),int(395*s)); ys=np.array([np.where(hole[:,x])[0].min() for x in xs]); ok=np.ones(len(xs),bool)
for _ in range(6):
    p=np.polyfit(xs[ok],ys[ok],4); r=ys-np.polyval(p,xs); ok=abs(r)<max(3,2*r[ok].std())
print('fit',ok.mean(),abs(r[ok]).max())
A=np.array(im); 
for x in range(int(34*s),int(444*s)):
    y=np.polyval(p,x); A[int(y)+4:int(445*s),x,3]=0; A[int(y)-3:int(y)+4,x]=(24,14,18,255)
Image.fromarray(A).save('card/hat_cut.png'); v=Image.new('RGBA',im.size,(36,87,74,255)); v.alpha_composite(Image.fromarray(A)); v.convert('RGB').resize((600,507)).save('v_hat.png')
