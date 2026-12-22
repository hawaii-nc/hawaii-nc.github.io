"""Painted markings for the ships, drawn with Archivo (OFL).  python3 decals.py <outdir> <Archivo.ttf>"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
O,FN=sys.argv[1],sys.argv[2];os.makedirs(O,exist_ok=True);INK=(26,30,38,255);OR=(222,96,22,255);RD=(170,34,24,255);YE=(226,168,34,255);WH=(228,226,220,255)
def F(s,w=700,wd=110):
    f=ImageFont.truetype(FN,s);f.set_variation_by_axes([w,wd] if f.get_variation_axes()[0]["name"] in(b"Weight","Weight") else [wd,w]);return f
def new(w,h):i=Image.new("RGBA",(w,h),(0,0,0,0));return i,ImageDraw.Draw(i)
# hull patches run bow-to-stern along u and around the hull along v, so art is turned to match when saved
def save(i,n,turn=False):i.save(f"{O}/{n}.png")
i,d=new(2048,640);d.text((40,300),"K\u014cLEA",font=F(470,800,118),fill=INK,anchor="lm");d.rectangle((1560,100,1590,520),fill=OR);d.text((1630,170),"SURVEY SHIP",font=F(62,600),fill=INK,anchor="lm");d.text((1630,260),"CREW 4",font=F(62,600),fill=INK,anchor="lm");d.text((1630,350),"NC-29",font=F(62,600),fill=INK,anchor="lm");d.rectangle((1630,430,2000,446),fill=INK);d.rectangle((1630,466,1880,482),fill=INK);save(i,"name")
i,d=new(1400,360);d.text((30,170),"M\u014cL\u012a",font=F(300,800,116),fill=INK,anchor="lm");d.text((960,120),"SCOUT 1",font=F(70,650),fill=OR,anchor="lm");d.text((960,220),"NC-29/S",font=F(54,600),fill=INK,anchor="lm");save(i,"moli")
i,d=new(1024,256)
for k in range(-2,12):d.polygon([(k*100,60),(k*100+50,60),(k*100+50-60,0),(k*100-60,0)],fill=YE);d.polygon([(k*100+50,60),(k*100+100,60),(k*100+40,0),(k*100-10,0)],fill=INK)
d.text((20,120),"CAUTION",font=F(64,800),fill=RD,anchor="lm");d.text((20,190),"HOT SURFACE  KEEP CLEAR 3 M",font=F(46,650),fill=INK,anchor="lm");save(i,"warn")
i,d=new(128,2048)
for k in range(0,32):
    if k%2==0:d.polygon([(0,k*64),(128,k*64+44),(128,k*64+44+64),(0,k*64+64)],fill=OR)
save(i,"chev")
i,d=new(512,256);d.rectangle((6,6,506,250),outline=INK,width=5);d.text((28,52),"AVIONICS BAY",font=F(44,750),fill=INK,anchor="lm");d.text((28,108),"LOOP A  28 VDC",font=F(34,600),fill=INK,anchor="lm");d.text((28,156),"TORQUE 12 NM",font=F(34,600),fill=INK,anchor="lm");d.rectangle((28,190,300,222),fill=OR);d.polygon([(420,60),(480,170),(360,170)],outline=RD,width=9);d.text((420,138),"!",font=F(64,800),fill=RD,anchor="mm");save(i,"stencil")
i,d=new(1400,300)
for k in range(9):
    if k%2==0:d.polygon([(k*150,300),(k*150+75,150),(k*150,0),(k*150+150,0),(k*150+225,150),(k*150+150,300)],fill=RD if k%4==0 else OR)
save(i,"stripe")

# the scout's cabin: switch labels, and a page of the logbook with a pencil sketch of the two craft closing (no words, only drawing)
i,d=new(1400,920);T=["CABIN FAN","PANEL LT","DOCK LT","BUS A","HEATER","CAMERA","RING PWR","BUS B"]
for k,t in enumerate(T):
    x,y=(1.75-1.23+(k%4)*.82)/3.5*1400,(1.15-.42+(k//4)*1.05)/2.3*920;d.text((x,y+118),t,font=F(34,650),fill=WH,anchor="mm");d.text((x-62,y-92),"ON",font=F(24,600),fill=WH,anchor="mm");d.line((x-80,y+94,x+80,y+94),fill=(228,226,220,120),width=2)
d.rectangle((20,20,1380,900),outline=(228,226,220,110),width=3);d.rectangle((990,498,1170,860),outline=OR,width=6) if False else None;save(i,"panel")
import math,random
random.seed(8);Q=3;i=Image.new("RGBA",(2200*Q//2,1520*Q//2),(219,212,192,255));d=ImageDraw.Draw(i);k_=Q/2;PC=(62,60,64)
def pen(pts,w=5,c=PC,rep=2):
    for _ in range(rep):
        q=[(x*k_+random.gauss(0,1.6),y*k_+random.gauss(0,1.6)) for x,y in pts];d.line(q,fill=c+(255,),width=int(w*k_/1.5),joint="curve")
for y in range(150,1500,62):d.line((0,y*k_,2200*k_,y*k_),fill=(178,184,188,255),width=2)
arc=lambda cx,cy,rx,ry,a,b,n=60:[(cx+rx*math.cos(math.radians(a+(b-a)*t/n)),cy+ry*math.sin(math.radians(a+(b-a)*t/n))) for t in range(n+1)]
# left leaf: capture ring seen head on, with its three guide petals
pen(arc(560,620,300,300,0,360));pen(arc(560,620,262,262,8,368));pen(arc(560,620,150,150,0,360),3)
for a in(90,210,330):
    c,s=math.cos(math.radians(a)),-math.sin(math.radians(a));q=lambda r,t:(560+r*c-t*s,620+r*s+t*c);pen([q(305,-60),q(420,-38),q(420,38),q(305,60)],5)
for a in range(0,360,15):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));pen([(560+266*c,620+266*s),(560+296*c,620+296*s)],3,rep=1)
pen([(180,620),(940,620)],2,(140,120,110),1);pen([(560,220),(560,1040)],2,(140,120,110),1);pen([(220,1180),(900,1180)],3);pen([(220,1160),(220,1200)],3);pen([(900,1160),(900,1200)],3)
for r in range(3):pen([(230+random.random()*30,1290+r*62),(520+random.random()*330,1290+r*62)],2.4,(150,146,146),1)
# right leaf: high-wing plane closing on a ring, side view, with the approach line
o=1130;pen([(o+120,560),(o+190,520),(o+330,512),(o+390,460),(o+520,452),(o+600,512),(o+790,540),(o+800,560),(o+600,590),(o+420,612),(o+220,600),(o+120,560)]);pen([(o+360,452),(o+560,446)],8);pen([(o+720,535),(o+770,440),(o+805,440),(o+800,555)]);pen(arc(o+330,672,34,34,0,360),6);pen([(o+345,610),(o+332,640)]);pen(arc(o+108,560,10,78,0,360),3)
pen([(o+90,560),(o-10,560)],3,(178,72,24),1);pen(arc(o+20,560,20,120,-90,90),4);pen([(o+100,840),(o+260,800),(o+420,790),(o+620,850),(o+840,960)],4,(178,72,24));pen([(o+100,1010),(o+100,760)],3);pen([(o+100,1010),(o+900,1010)],3)
for x in range(200,900,100):pen([(o+x,1000),(o+x,1022)],2,rep=1)
for r in range(4):pen([(o+110+random.random()*20,1160+r*62),(o+480+random.random()*380,1160+r*62)],2.4,(150,146,146),1)
i=i.resize((2200,1520),Image.LANCZOS);save(i,"page")
