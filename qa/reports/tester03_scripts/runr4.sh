#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4
P=r4_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r4_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
echo "START $(date +%T)" > $P
T03HOLD=2600 run title1280 600 python3 s0_title.py 1280 720
T03HOLD=2600 run title844 600 python3 s0_title.py 844 390
T03HOLD=1200,2200,6000 run ui1280 900 python3 s5r4.py 1280 720
T03HOLD=1200,2200,6000 run ui844 900 python3 s5r4.py 844 390
run s3 1200 python3 s3r4.py
T03HOLD=2800 run clips 4200 python3 s1r4_clips.py 1280 720 desk 1.5 -9
T03HOLD=2800,1200,380,120,6000 run desk 3000 python3 s1r4.py 1280 720 desk
run s2 1500 python3 s2_orbit.py
run parked 900 python3 s7_parked.py
T03HOLD=2800,1200,380,120 run phoneFL 1500 python3 s4r4.py 844 390 phoneFL -5.5
T03HOLD=2800 run hs1280 600 python3 s6r4.py 1280 720
T03HOLD=2800 run hs844 600 python3 s6r4.py 844 390
T03HOLD=2800,380,120 run creep 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
T03HOLD=2800,380,120 run lateral 900 python3 s8_lateral.py 1280 720 lateral_X3.4 3.4
GAMEONLY=1 T03HOLD=2800 run clipsph 2400 python3 s1r4_clips.py 844 390 phone 1.5 -9
NOCHASE=1 T03HOLD=2800,1200,380,120,6000 run phone 2400 python3 s1r4.py 844 390 phone
echo ALLDONE >> $P
