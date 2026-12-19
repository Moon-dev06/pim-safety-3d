#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r8_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r8_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
run fx1280 1200 python3 s13_fx.py 1280 720
SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120,6000 run deskD 2400 python3 s1r4.py 1280 720 deskD
T03HOLD=2800,380,120 run creep 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
T03HOLD=2800,380,120 run lateral 900 python3 s8_lateral.py 1280 720 lateral_X3.4 3.4
run fx844 1200 python3 s13_fx.py 844 390
SEGY=-170 ENDY=-50 T03HOLD=2800,1200,380,120,6000 run deskA 3600 python3 s1r4.py 1280 720 deskA
echo ALLDONE >> $P
