from PIL import Image
o=Image.new('RGB',(1900,1000));P='/root/w/out/pg/h-'
a=Image.open(P+'1440x900-0.jpg').resize((800,500));o.paste(a,(0,0));a=Image.open(P+'1920x1080-0.jpg').resize((800,450));o.paste(a,(0,510))
a=Image.open(P+'820x1180-0.jpg').resize((500,720));o.paste(a,(810,0))
for i,n in enumerate(('390x844-0','360x640-0','390x844-4')):
    a=Image.open(P+n+'.jpg');a=a.resize((280,int(280*a.height/a.width)));o.paste(a,(1320+290*(i%2),0 if i<2 else 610))
o.save('/root/w/out/pg/h.png')
