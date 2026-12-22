#!/bin/bash
cd /root/w
while pgrep -f lib/envs.py >/dev/null; do sleep 2; done
F=${1:-0,20,30,36,48,60,74,88,108}
./blender/blender -b --factory-startup -P lib/plate.py -- d /root/w/out/pt .5 16 $F 2>&1 | grep -E "PLATE|rror" | grep -v CUEW
./blender/blender -b --factory-startup -P lib/herolayer.py -- d /root/w/out/ht .5 32 $F 2>&1 | grep -E "HERO|rror" | grep -v CUEW
python3 lib/comp.py d out/pt out/ht out/ct $F 3 .5 && python3 lib/sheet.py '/root/w/out/ct/*.png' /root/w/out/ct.png 3 640
