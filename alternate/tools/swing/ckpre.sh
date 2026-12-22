#!/bin/bash
# rebuild still poses in parallel, render previews, one sheet
cd /root/w; for n in sit hang phone; do python3 lib/stillpose.py $n > out/st/b_$n.log 2>&1 & done; wait; grep -hE "Error" -B3 out/st/b_*.log
./st.sh .5 24 ${@:-face sit hang phone-d}
python3 - <<'P'
from PIL import Image
o=Image.new('RGB',(1800,1240),(169,208,236));f=lambda n:Image.open(f'/root/w/out/st/{n}.png')
a=f('face').convert('RGBA').resize((700,700));o.paste(a,(0,0),a);a=f('sit').resize((700,448));o.paste(a,(0,740),a);a=f('hang').resize((420,630));o.paste(a,(700,0),a);a=f('phone-d');w,h=a.size;o.paste(a.crop((int(w*.40),int(h*.30),int(w*.92),int(h*.95))).resize((680,478)),(1120,0));o.paste(a.resize((1080,607)),(720,633));o.save('/root/w/out/st/ck2.png')
P
