# final images into the site: pack.py film d|p quality | stills | switch
import sys,os,cv2,numpy as np;from PIL import Image;from concurrent.futures import ThreadPoolExecutor
D='/home/user/hawaii-nc.github.io/alternate/assets/img/swing/';W='/root/w/out/'
def film(f,q):
    o=f'{D}film/{f}/';os.makedirs(o,exist_ok=True)
    def one(i):
        p=f'{W}F/{f}/{i:03d}.png'
        if os.path.exists(p):Image.open(p).convert('RGB').save(f'{o}{i:03d}.webp',quality=q,method=6);return os.path.getsize(f'{o}{i:03d}.webp')
        return 0
    with ThreadPoolExecutor(4) as e:s=list(e.map(one,range(121)))
    print(f,'frames',sum(x>0 for x in s),'total MB',sum(s)/1e6,'avg KB',sum(s)/max(1,sum(x>0 for x in s))/1e3,'max KB',max(s)/1e3)
def stills():
    os.makedirs(D,exist_ok=True)
    for n,w,m in(('sit',1400,.02),('hang',1000,0)):
        a=Image.open(f'{W}st/{n}.png');A=np.array(a);b=np.argwhere(A[...,3]>10);y0,x0=b.min(0);y1,x1=b.max(0);y0=385 if n=='hang' else max(0,y0-8);print(n,a.size,'bbox',x0,y0,x1,y1);a=a.crop((max(0,x0-10),y0,min(a.width,x1+10),min(a.height,y1+10)));print(n,'crop',a.size);a.save(f'{D}{n}.webp',quality=86,alpha_quality=92,method=6);print(os.path.getsize(f'{D}{n}.webp')/1e3)
    for n in('phone-d','phone-p'):o=f'{D}{"phone" if n[-1]=="d" else n}.webp';Image.open(f'{W}st/{n}.png').convert('RGB').save(o,quality=84,method=6);print(o,os.path.getsize(o)/1e3)
def switch():Image.open(f'{W}F/d/000.png').convert('RGB').resize((1600,900),3).save(D+'switch.webp',quality=82,method=6);print(os.path.getsize(D+'switch.webp')/1e3)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='film':film(a[1],int(a[2]))
    else:globals()[a[0]]()
