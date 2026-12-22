#!/bin/bash
# meshes, panoramas, then nine test frames
cd /root/w; rm -rf scene/ck scene/env out/pt out/ht out/ct
python3 lib/anim.py 3 0-120 > out/anim.log 2>&1
./blender/blender -b --factory-startup -P lib/envs.py > out/env.log 2>&1
bash run_test.sh 0,20,30,36,48,60,74,88,108
