#!/bin/bash
# the whole final run, resumable at every step
cd /root/w; mkdir -p out/F
python3 lib/stillpose.py phone > out/st/b_phone.log 2>&1
./st.sh 1 40 city-d city-p >> out/queue.log 2>&1; ./st.sh 1 72 phone-d phone-p sit hang >> out/queue.log 2>&1
rm -f scene/ck/[01]*.npz; (nice -n 4 python3 lib/anim.py 2 0-120 > out/anim.log 2>&1) & A=$!
for f in d p; do
  ./plates.sh $f; [ $f = d ] && wait $A
  ./blender/blender -b --factory-startup -P lib/herolayer.py -- $f /root/w/out/H$f 1 40 0-120 > out/H$f.log 2>&1
  python3 lib/comp.py $f out/P$f out/H$f out/F/$f 0-120 3 1 > out/F$f.log 2>&1; echo done $f >> out/queue.log
done
