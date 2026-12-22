#!/bin/bash
cd /root/w; rm -f scene/ck/[01]*.npz; nice -n 5 python3 lib/anim.py 2 0-120 > out/anim.log 2>&1 &
for n in hang; do python3 lib/stillpose.py $n > out/st/b_$n.log 2>&1; done
./st.sh 1 72 phone-d phone-p sit hang > out/st/re.log 2>&1; python3 lib/pack.py stills >> out/st/re.log 2>&1
wait; echo poses done >> out/queue.log
