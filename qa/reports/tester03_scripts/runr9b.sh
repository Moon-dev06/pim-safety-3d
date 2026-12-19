#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5b
P=r9_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r9_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE $P; do sleep 10; done
SEGY=-170 ENDY=-160 T03HOLD=2800,1200,380,120,6000 run deskA6 900 python3 s1r4.py 1280 720 deskA6
echo ALLDONE_B >> $P
