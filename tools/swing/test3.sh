#!/bin/bash
# tall framing check, small
cd /root/w; F=0,22,30,44,60,76,108; rm -rf out/ptp out/htp out/ctp; rm -f scene/ck/[01]*.npz; python3 lib/anim.py 3 $F > out/anim.log 2>&1
P="nice -n 0 ./blender/blender -b --factory-startup -P"
$P lib/plate.py -- p /root/w/out/ptp .3 6 $F > out/ptp.log 2>&1; $P lib/herolayer.py -- p /root/w/out/htp .3 14 $F > out/htp.log 2>&1
python3 lib/comp.py p out/ptp out/htp out/ctp $F 2 .3 >out/ctp.log 2>&1; python3 lib/sheet.py '/root/w/out/ctp/*.png' /root/w/out/ctp.png 7 270
