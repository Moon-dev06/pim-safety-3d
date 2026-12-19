#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r6_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r6_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
run wheels 1500 python3 s12_wheels.py
run s2 1500 python3 s2_orbit.py
run parked 900 python3 s7_parked.py
T03HOLD=2200,6000 run hint1280 900 python3 s5b_fall.py 1280 720
T03HOLD=2200,6000 run hint844 900 python3 s5b_fall.py 844 390
T03HOLD=2200 run fall1280 600 python3 s5c_fall.py 1280 720
T03HOLD=2200 run fall844 600 python3 s5c_fall.py 844 390
T03HOLD=2800 run clips 6000 python3 s1r4_clips.py 1280 720 desk 1.5 -9
GAMEONLY=1 T03HOLD=2800 run clipsph 2400 python3 s1r4_clips.py 844 390 phone 1.5 -9
T03HOLD=2800,380,120 run creep 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
T03HOLD=2800,380,120 run lateral 900 python3 s8_lateral.py 1280 720 lateral_X3.4 3.4
run s3 1200 python3 s3r4.py
SEGY=-90 ENDY=-40 T03HOLD=2800,1200,380,120,6000 run deskP 1800 python3 s1r4.py 1280 720 deskP
NOCHASE=1 SEGY=-90 T03HOLD=2800,1200,380,120,6000 run phoneP 2400 python3 s1r4.py 844 390 phoneP
echo ALLDONE >> $P
