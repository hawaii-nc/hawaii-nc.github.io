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
