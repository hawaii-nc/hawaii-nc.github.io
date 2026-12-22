from PIL import Image
o=Image.new('RGB',(1900,1130));P='/root/w/out/pg/c-';x=0
for n,w in(('1440x900',760),('820x1180',380),('390x844',290),('1920x1080',0)):
    if not w:continue
    a=Image.open(P+n+'-wcontact.jpg');a=a.resize((w,int(w*a.height/a.width)));o.paste(a,(x,0));f=Image.open(P+n+'-footer.jpg');f=f.resize((w,int(w*f.height/f.width)));o.paste(f,(x,a.height+6));x+=w+8
a=Image.open(P+'1920x1080-wcontact.jpg').resize((440,248));o.paste(a,(x,0));a=Image.open(P+'390x844-wprojects.jpg').resize((290,628));o.paste(a,(x,260));o.save('/root/w/out/pg/c.png')
