#!/bin/bash
# after the plates: queue2.sh d|p quality ; Cheeks, grade, WebP and push, in batches
cd /root/w; f=$1; q=$2; R=/home/user/hawaii-nc.github.io
while pgrep -f "plates.sh $f" >/dev/null; do sleep 5; done
[ $f = p ] && ./plates.sh p
for b in ${3:-0,26,44,60,76,108 0-20 21-40 41-60 61-80 81-100 101-120}; do
  ./blender/blender -b --factory-startup -P lib/herolayer.py -- $f /root/w/out/H$f 1 40 $b >> out/H$f.log 2>&1
  python3 lib/comp.py $f out/P$f out/H$f out/F/$f $b 3 1 >> out/F$f.log 2>&1
  python3 lib/pack.py film $f $q >> out/queue.log 2>&1
  (cd $R; git add assets/img/swing/film; git commit -qm "Rebound: film frames $f $b

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01JzWNokb5uY3hYz1Poa9Tcq"; git push -q origin claude/world-swing) >> out/queue.log 2>&1
  echo "$(date -u +%H:%M) batch $f $b" >> out/queue.log
done
