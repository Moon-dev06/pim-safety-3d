#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4/v9b
P=r5_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r5_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
run s3 1200 python3 s3r4.py
SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120 run deskD 2400 python3 s1r4.py 1280 720 deskD
T03HOLD=2800 run clips 6000 python3 s1r4_clips.py 1280 720 desk 1.5 -9
T03HOLD=2200,6000 run fall1280 900 python3 s5b_fall.py 1280 720
T03HOLD=2200,6000 run fall844 900 python3 s5b_fall.py 844 390
run ctx 600 python3 s10_ctx.py
T03HOLD=2800,380,120 run creep2 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
NOCHASE=1 SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120,6000 run phoneD 1800 python3 s1r4.py 844 390 phoneD
SEGY=-170 ENDY=-50 T03HOLD=2800,1200,380,120,6000 run deskA 3000 python3 s1r4.py 1280 720 deskA
echo ALLDONE >> $P
