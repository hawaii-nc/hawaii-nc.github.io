#!/bin/bash
# st.sh scale spp names...
cd /root/w; s=$1;p=$2;shift 2
for n in "$@"; do rm -f out/st/$n.exr; timeout 1500 ./blender/blender -b --factory-startup -P lib/stills.py -- $n $s $p out/st 2>&1 | grep -E "STILL|Error|line "|grep -v CUEW; case $n in city*|env) ;; *) python3 lib/stillcomp.py $n out/st $s out/st/$n.png;; esac; done
