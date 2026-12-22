#!/bin/bash
# final city plates, resumable: plates.sh d|p
cd /root/w; f=$1; o=out/P$f; mkdir -p $o; B="./blender/blender -b --factory-startup -P lib/plate.py --"
$B $f /root/w/$o 1 28 0-20 >> $o.log 2>&1
$B $f /root/w/$o 1 20 98-120 >> $o.log 2>&1
$B $f /root/w/$o .8 14 21-28,84-97 >> $o.log 2>&1
$B $f /root/w/$o .667 14 29-83 >> $o.log 2>&1
