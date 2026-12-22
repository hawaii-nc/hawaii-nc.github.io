#!/bin/bash
cd /root/w; F=0,20,26,30,36,44,52,60,68,76,84,108; rm -rf out/pt out/ht out/ct scene/ck/[01]*.npz out/ptp out/htp out/ctp
python3 lib/anim.py 4 $F > out/anim.log 2>&1; ./ckpre.sh > out/ckpre.log 2>&1
P="./blender/blender -b --factory-startup -P"
$P lib/plate.py -- d /root/w/out/pt .5 10 $F > out/pt.log 2>&1; $P lib/herolayer.py -- d /root/w/out/ht .5 20 $F > out/ht.log 2>&1
python3 lib/comp.py d out/pt out/ht out/ct $F 3 .5 >out/ct.log 2>&1; python3 lib/sheet.py '/root/w/out/ct/*.png' /root/w/out/ct.png 3 640
