#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5b
P=r9_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r9_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
run wheels 1500 python3 s12_wheels.py
KINDS=C CDT=0.1 GAMEONLY=1 T03HOLD=2800 run clipC1280 3000 python3 s1r4_clips.py 1280 720 deskC 1.5 -9
KINDS=C CDT=0.1 GAMEONLY=1 T03HOLD=2800 run clipC844 3000 python3 s1r4_clips.py 844 390 phoneC 1.5 -9
run fx1280 1200 python3 s13_fx.py 1280 720
run s3 1500 python3 s3r4.py
run parked 900 python3 s7_parked.py
T03HOLD=2800 run clips 6000 python3 s1r4_clips.py 1280 720 desk 1.5 -9
SEGY=-170 ENDY=-160 T03HOLD=2800,1200,380,120 run deskA 900 python3 s1r4.py 1280 720 deskA
echo ALLDONE >> $P
