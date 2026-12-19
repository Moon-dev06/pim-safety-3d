#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r7_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r7_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
run fx1280 1200 python3 s13_fx.py 1280 720
T03HOLD=2600 run title1280 600 python3 s0_title.py 1280 720
T03HOLD=2600 run title844 600 python3 s0_title.py 844 390
run wheels 1500 python3 s12_wheels.py
run s2 1800 python3 s2_orbit.py
run parked 900 python3 s7_parked.py
T03HOLD=2200,6000 run hint1280 900 python3 s5b_fall.py 1280 720
T03HOLD=2200,6000 run hint844 900 python3 s5b_fall.py 844 390
T03HOLD=2200 run fall1280 600 python3 s5c_fall.py 1280 720
T03HOLD=2200 run fall844 600 python3 s5c_fall.py 844 390
T03HOLD=2800 run clips 6000 python3 s1r4_clips.py 1280 720 desk 1.5 -9
run s3 1500 python3 s3r4.py
GAMEONLY=1 T03HOLD=2800 run clipsph 3000 python3 s1r4_clips.py 844 390 phone 1.5 -9
T03HOLD=2800 run hs1280 600 python3 s6r4.py 1280 720
T03HOLD=2800 run hs844 600 python3 s6r4.py 844 390
SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120,6000 run deskD 2400 python3 s1r4.py 1280 720 deskD
NOCHASE=1 SEGY=-50 SEGN=60 T03HOLD=2800,1200,380,120,6000 run phoneD 2400 python3 s1r4.py 844 390 phoneD
T03HOLD=2800,380,120 run creep 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
T03HOLD=2800,380,120 run lateral 900 python3 s8_lateral.py 1280 720 lateral_X3.4 3.4
run fx844 1200 python3 s13_fx.py 844 390
SEGY=-170 ENDY=-50 T03HOLD=2800,1200,380,120,6000 run deskA 3600 python3 s1r4.py 1280 720 deskA
NOCHASE=1 SEGY=-170 ENDY=-50 T03HOLD=2800,1200,380,120,6000 run phoneA 3600 python3 s1r4.py 844 390 phoneA
echo ALLDONE >> $P
