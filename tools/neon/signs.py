"""Shop signs, deck markings and stencils, drawn with OFL fonts.  python3 signs.py <fonts dir> <out dir>
   All the businesses are invented. Hawaiian: hale kuʻai = shop, hale ʻaina = eating house, makeke = market, iʻa = fish,
   waʻa = canoe, pua = flower, holo moana = seafaring, kope = coffee, e komo mai = come in, e makaʻala = watch out."""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);R=np.random.default_rng(5)
def font(n,s,wt=None,wd=None):
    f=ImageFont.truetype(f"{F}/{n}.ttf",s)
    if wt:
        ax=f.get_variation_axes();f.set_variation_by_axes([wd or 100,wt] if len(ax)==2 and "idth" in str(ax[0]["name"]) else ([wt,wd or 100] if len(ax)==2 else [wt]))
    return f
hub=lambda s,wt=800,wd=100:font("Hubot",s,wt,wd)
OK=lambda t:t.replace("ʻ","‘")   # the font has no okina; its opening quote is the same shape
def wear(im,k=.16):
    """Uneven backlight and a little dirt, so no sign looks like a flat rectangle."""
    a=np.asarray(im,"f4");h,w=a.shape[:2];n=Image.fromarray((R.random((max(2,h//70+2),max(2,w//70+2)))*255).astype("u1")).resize((w,h),3);n=np.asarray(n,"f4")/255
    t=.5+.5*np.cos(np.arange(h)/h*6.283*max(2,h//180))[:,None]*.35;a*=((1-k)+k*2*n*t)[...,None];return Image.fromarray(a.clip(0,255).astype("u1"))
def save(n,im,k=.16):wear(im.convert("RGB"),k).save(f"{O}/{n}.png")
def fit(d,t,f,w,h,**k):
    t=OK(t)
    s=int(h*1.2)
    while s>8:
        q=f(s,**k);b=d.textbbox((0,0),t,font=q)
        if b[2]-b[0]<=w and b[3]-b[1]<=h:return q,b
        s=int(s*.95)
    return q,b
def center(d,box,t,f,fill,**k):
    x0,y0,x1,y1=box;t=OK(t);q,b=fit(d,t,f,x1-x0,y1-y0,**k);d.text(((x0+x1-b[2]-b[0])/2,(y0+y1-b[3]-b[1])/2),t,font=q,fill=fill)
zen=lambda s:font("ZenK",s)
def vertical(n,t,bg,fg,foot=None,f=zen,line=None):
    k=len(t);W=256;H=int(W*.98*k)+(200 if foot else 60);im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
    if line:d.rectangle((10,10,W-11,H-11),outline=line,width=7)
    for i,c in enumerate(t):center(d,(36,30+i*250,W-36,30+i*250+215),c,f,fg)
    if foot:center(d,(26,H-150,W-26,H-60),foot,hub,fg,wt=700)
    save(n,im)
def wide(n,t,bg,fg,sub=None,f=hub,size=(1024,256),line=None,**k):
    im=Image.new("RGB",size,bg);d=ImageDraw.Draw(im);w,h=size;p=int(h*.16)
    if line:d.rectangle((8,8,w-9,h-9),outline=line,width=8)
    center(d,(p*1.4,p,w-p*1.4,h*(.66 if sub else .86)),t,f,fg,**k)
    if sub:center(d,(p*2,h*.70,w-p*2,h*.88),sub,zen if ord(sub[0])>0x2fff else hub,fg)
    save(n,im)
def tube(n,t,c,f=hub,size=(1024,300),bg=(5,6,7),**k):
    """Glass tubing: a bright core inside a soft halo."""
    im=Image.new("L",size,0);d=ImageDraw.Draw(im);w,h=size;x,b=fit(d,t,f,w*.86,h*.62,**k);d.text(((w-b[2]-b[0])/2,(h-b[3]-b[1])/2),t,font=x,fill=0,stroke_width=5,stroke_fill=255);d.text(((w-b[2]-b[0])/2,(h-b[3]-b[1])/2),t,font=x,fill=0)
    a=np.asarray(im,"f4")/255;g=np.asarray(im.filter(ImageFilter.GaussianBlur(15)),"f4")/255;g2=np.asarray(im.filter(ImageFilter.GaussianBlur(2)),"f4")/255
    c=np.array(c,"f4");o=np.array(bg,"f4")+g[...,None]*c*.6+g2[...,None]*(c*.75+70)+a[...,None]*40;Image.fromarray(o.clip(0,255).astype("u1")).save(f"{O}/{n}.png")
INK=(16,18,20);CREAM=(255,226,182);AMB=(255,150,52);COR=(255,64,52);TEA=(40,150,150);PAL=(214,236,244)
vertical("v_kohi","珈琲",CREAM,INK,"KOPE");vertical("v_ichiba","市場",AMB,INK,"MĀKEKE");vertical("v_shokudo","港湾食堂",(150,18,16),(255,214,170),line=(255,170,90))
vertical("v_kasa","傘修理",PAL,(20,70,80),"UMBRELLAS");vertical("v_hana","花屋",(12,14,15),COR,"PUA",line=COR);vertical("v_yakkyoku","薬局",(18,92,84),(230,255,248));vertical("v_sento","銭湯",(20,70,92),CREAM,"BATHS")
vertical("v_hon","書店",CREAM,(120,24,20),"BOOKS");vertical("v_udon","うどん",CREAM,INK);vertical("v_sengu","船具",(10,12,14),AMB,"WAʻA",line=AMB);vertical("v_seibi","電機整備",PAL,INK,"REPAIR")
vertical("v_hotel","HOTEL",(8,10,12),COR,f=lambda s:hub(s,900,110));vertical("v_ferry","FERRY",(16,74,80),CREAM,f=lambda s:hub(s,900,110));vertical("v_open","OPEN",CREAM,(150,26,20),f=lambda s:hub(s,900,110))
wide("w_noodle","NIGHT NOODLES",CREAM,(140,24,18),"夜のうどん");wide("w_ice","SHAVE ICE",PAL,(200,40,34),"かき氷");wide("w_plate","PLATE LUNCH",AMB,INK,"HALE ʻAINA");wide("w_reef","REEF DISTRICT",(9,12,14),CREAM,"PIER 7 TO 19",line=(120,110,90))
wide("w_kuai","HALE KŪʻAI",(18,96,92),CREAM,"乾物・雑貨");wide("w_surf","SURF REPAIR",CREAM,(18,84,92),"波乗り修理");wide("w_ia","IʻA HOU",(12,40,52),CREAM,"鮮魚");wide("w_dry","DRY DOCK",(9,11,12),AMB,line=AMB);wide("w_slow","SLOW TIDE HOTEL",(9,11,12),PAL,line=PAL)
tube("n_open","E KOMO MAI",COR,wt=600);tube("n_rain","RAIN CHECK",(255,120,40),wt=600);tube("n_low","LOW TIDE",(90,220,220),wt=600);tube("n_ramen","ラーメン",(255,130,50),f=lambda s:font("ZenB",s));tube("n_pua","PUA",COR,wt=600,size=(700,300));tube("n_sushi","寿司",COR,f=lambda s:font("ZenB",s),size=(620,320));tube("n_late","OPEN LATE",(255,170,90),wt=600)
# big screens: quiet pictures rather than adverts
def dots(n,a,cell=6):
    h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];m=np.clip(1.35-np.hypot((x%cell)-cell/2+.5,(y%cell)-cell/2+.5)/cell*2.1,.12,1);b=np.asarray(Image.fromarray(a.clip(0,255).astype("u1")).resize((w//cell,h//cell),4).resize((w,h),0),"f4");Image.fromarray((b*m[...,None]).clip(0,255).astype("u1")).save(f"{O}/{n}.png")
def waves(n,w,h,c0,c1,t):
    y,x=np.mgrid[0:h,0:w].astype("f4");v=np.zeros((h,w),"f4")
    for i in range(9):
        q=(i+.5)/9*h+np.sin(x/w*6.283*(1.3+.12*i)+i*.9)*h*.045*(1+.3*i/9);v=np.where(y>q,(i+1)/9,v);v+=np.exp(-((y-q)/(h*.004))**2)*.5
    a=np.array(c0,"f4")*(1-v[...,None].clip(0,1))+np.array(c1,"f4")*v[...,None];im=Image.fromarray(a.clip(0,255).astype("u1"));d=ImageDraw.Draw(im)
    if t:center(d,(w*.1,h*.10,w*.9,h*.26),t,hub,CREAM,wt=700)
    dots(n,np.asarray(im,"f4"))
waves("s_tide",720,1140,(255,150,80),(14,58,66),"HOLO MOANA");waves("s_sea",1200,560,(16,24,30),(48,170,168),None)
im=Image.new("RGB",(720,1140),(10,12,14));d=ImageDraw.Draw(im)
for k in range(5):
    a=k/5*6.283-1.57;cx,cy=360+np.cos(a)*165,470+np.sin(a)*165;p=Image.new("L",(720,1140),0);ImageDraw.Draw(p).ellipse((cx-170,cy-120,cx+170,cy+120),fill=255);p=p.rotate(-np.degrees(a),center=(cx,cy));im.paste(Image.new("RGB",im.size,(255,80+k*6,62)),mask=p.point(lambda v:int(v*.72)))
d=ImageDraw.Draw(im);d.line((360,470,470,300),fill=(255,205,120),width=16)
for k in range(9):d.ellipse((428+k*6-9,360-k*8-9+R.integers(-12,12),428+k*6+9,360-k*8+9),fill=(255,220,140))
center(d,(90,850,630,950),"花屋 PUA",zen,CREAM);dots("s_pua",np.asarray(im,"f4"))
# stencils for the drone and the crates
def sten(n,t,size=(1024,256),**k):
    im=Image.new("L",size,0);center(ImageDraw.Draw(im),(20,20,size[0]-20,size[1]-20),t,hub,255,**k);im.save(f"{O}/{n}.png")
sten("t_id","KH-07",wt=800,wd=110);sten("t_step","NO STEP",wt=700);sten("t_lift","LIFT POINT",wt=700);sten("t_mass","MAX 1200 KG",wt=600)

# ---------- the landing deck: signed distance to each marking, so edges stay crisp right under the camera ----------
from scipy.ndimage import distance_transform_edt as edt
S=4096;M=40.0;px=S/M                      # 40 m square, origin at its centre, +y up the picture
def P(x,y):return((x+M/2)*px,(M/2-y)*px)
def deck():
    a=Image.new("L",(S,S),0);d=ImageDraw.Draw(a);b=Image.new("L",(S,S),0);e=ImageDraw.Draw(b)
    C0=4.6
    def ring(dr,r,w,a0=0,a1=360):x0,y0=P(-r,C0+r);x1,y1=P(r,C0-r);dr.arc((x0,y0,x1,y1),a0,a1,fill=255,width=int(w*px))
    for k in range(4):ring(d,10.0,.40,k*90+7,k*90+83)
    ring(d,8.6,.07)
    for k in range(36):
        t=k/36*6.283;r0,r1=10.35,10.35+(.75 if k%3 else 1.35);d.line((*P(r0*np.cos(t),C0+r0*np.sin(t)),*P(r1*np.cos(t),C0+r1*np.sin(t))),fill=255,width=int(.1*px))
    for s in(-1,1):      # flight line to the edge
        for i in range(5):
            y=12.6+i*1.0;x=s*1.6;d.polygon([P(x-.5,y),P(x,y+.62),P(x+.5,y),P(x+.5,y+.26),P(x,y+.88),P(x-.5,y+.26)],fill=255)
    f=hub(int(7.6*px),900,105);t="7";q=d.textbbox((0,0),t,font=f);cx,cy=P(0,1.7);d.text((cx-(q[2]+q[0])/2,cy-(q[3]+q[1])/2),t,font=f,fill=255)
    def label(dr,t,x,y,h,rot=0,ff=hub,**k):
        t=OK(t);f=ff(int(h*px),**k);q=dr.textbbox((0,0),t,font=f);im=Image.new("L",(q[2]+20,q[3]+20),0);ImageDraw.Draw(im).text((10,10),t,font=f,fill=255);im=im.rotate(rot,expand=True);X,Y=P(x,y);dr._image.paste(255,(int(X-im.width/2),int(Y-im.height/2)),im)
    label(d,"REEF DISTRICT LANDING",0,-3.35,.50,wt=700,wd=110);label(d,"E MAKAʻALA",-13.4,3.5,.7,90,wt=800,wd=105);label(d,"KEEP CLEAR OF ROTORS",13.4,3.0,.55,-90,wt=700,wd=105);label(d,"着陸帯",0,-4.35,.44,0,zen)
    for s in(-1,1):      # amber edge line and service lane
        e.rectangle((*P(s*16.4-.11,19.4),*P(s*16.4+.11,-19)),fill=255);e.line((*P(s*12.4,-19),*P(s*12.4,19.2)),fill=255,width=int(.08*px))
        for i in range(26):e.polygon([P(s*16.9-.35,-19+i*1.5),P(s*16.9+.35,-18.4+i*1.5),P(s*16.9+.35,-17.9+i*1.5),P(s*16.9-.35,-18.5+i*1.5)],fill=255)
    e.rectangle((*P(-16.4,18.6),*P(16.4,18.36)),fill=255)
    for i in range(44):x=-16.2+i*.75;e.polygon([P(x,18.75),P(x+.38,18.75),P(x+.68,19.35),P(x+.30,19.35)],fill=255)
    def sdf(im):m=np.asarray(im)>127;s=(edt(m)-edt(~m))/px;return((s/.16*.5+.5).clip(0,1)*65535).astype("u2")
    Image.fromarray(sdf(a)).save(f"{O}/deck_white.png");Image.fromarray(sdf(b)).save(f"{O}/deck_amber.png")
deck()
print(len(os.listdir(O)),"files")
