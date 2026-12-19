#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4
P=r4_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r4_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_B $P; do sleep 5; done
T03HOLD=2800 run clips2 6000 python3 s1r4_clips.py 1280 720 desk 1.5 -9
echo ALLDONE_C >> $P
