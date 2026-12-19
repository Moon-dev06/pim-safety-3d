#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r6_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r6_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_C $P; do sleep 5; done
KINDS=C,A T03HOLD=2800 run clipsCA 4000 python3 s1r4_clips.py 1280 720 desk2 1.5 -9
echo ALLDONE_D >> $P
