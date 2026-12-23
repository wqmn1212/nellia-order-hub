import json,os,shutil,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
P='pack/넬리아_상세페이지'; shutil.rmtree('pack',ignore_errors=True)
N=P+'/네이버_스마트스토어'; C=P+'/쿠팡'; os.makedirs(N); os.makedirs(C)
g=json.load(open('hi/gif/meta.json')); s=json.load(open('hi/still/meta.json'))
def nav(k):
    m=g[k]; 
    if m['gif']: f=f"{k}_{m['name']}.gif"; shutil.copy('out/gifs/'+f,N+'/'+f)
    else: Image.open(f'hi/gif/{k}.png').convert('RGB').save(f"{N}/{k}_{m['name']}.jpg",quality=90,optimize=True,subsampling=0)
with ThreadPoolExecutor(4) as e: list(e.map(nav,sorted(g)))
grp=[[]]; h=0
W=780
sz={k:Image.open(f'hi/still/{k}.png').size for k in s}; hh={k:round(v[1]*W/v[0]) for k,v in sz.items()}
for k in sorted(s):
    if h+hh[k]>3000 and grp[-1]: grp.append([]); h=0
    grp[-1].append(k); h+=hh[k]
def cou(a):
    i,ks=a; o=Image.new('RGB',(W,sum(hh[k] for k in ks)),'white'); y=0
    for k in ks: o.paste(Image.open(f'hi/still/{k}.png').convert('RGB').resize((W,hh[k]),Image.LANCZOS),(0,y)); y+=hh[k]
    f=f"{C}/{i:02d}_{s[ks[0]]['name']}.jpg"; o.save(f,quality=93,optimize=True,subsampling=0); return os.path.basename(f),o.size,round(os.path.getsize(f)/1e6,2),ks
with ThreadPoolExecutor(4) as e: R=list(e.map(cou,enumerate(grp,1)))
for r in R: print(*r)
print('coupang files',len(R),'naver',len(os.listdir(N)))
for f in sorted(glob.glob(N+'/*')): print(os.path.basename(f),round(os.path.getsize(f)/1e6,2),end=' | ')
