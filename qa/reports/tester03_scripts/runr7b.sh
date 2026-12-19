#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r7_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r7_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE $P; do sleep 10; done
run fx1280b 1200 python3 s13_fx.py 1280 720
echo ALLDONE_B >> $P
