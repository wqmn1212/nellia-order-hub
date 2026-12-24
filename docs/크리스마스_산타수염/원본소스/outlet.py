# remove the foreign-type wall outlet: blend the flat wall colour across it
import numpy as np
from PIL import Image
def clean(im):
    s=im.width/900; a=np.asarray(im).astype(float).copy(); x0,x1=int(18*s),int(76*s)
    for y in range(int(1138*s),int(1246*s)):
        L=np.median(a[y,x0-int(8*s):x0],0); R=np.median(a[y,x1:x1+int(8*s)],0); t=np.linspace(0,1,x1-x0)[:,None]; a[y,x0:x1]=L*(1-t)+R*t
    return Image.fromarray(a.clip(0,255).astype('uint8'))
if __name__=='__main__':
    im=clean(Image.open('gen/a7.png').convert('RGB')); im.save('gen/b7.png'); im.crop((0,1850,700,2300)).save('v.jpg',quality=92)
