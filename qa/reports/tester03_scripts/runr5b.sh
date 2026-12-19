#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4/v9b
P=r5_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r5_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE $P; do sleep 5; done
SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120 run deskD2 2400 python3 s1r4.py 1280 720 deskD
echo ALLDONE_B >> $P
