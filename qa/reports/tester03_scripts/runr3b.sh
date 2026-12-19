#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r3
run() { local n=$1; shift; timeout $1 "${@:2}" > r3_$n.out 2>&1; echo "END $n $? $(date +%T)" >> r3_progress.txt; }
while pgrep -f "s1r3.py 1280" >/dev/null; do sleep 3; done
echo "END desk $(date +%T)" >> r3_progress.txt
T03HOLD=2800,1200,380,120 run phoneFL 1500 python3 s4r3.py 844 390 phoneFL -5.5
T03HOLD=2800 run clips 2400 python3 s1r3_clips.py 1280 720 desk 1.5 -9
run parked 900 python3 s7_parked.py
run s2 1200 python3 s2_orbit.py
run s3 900 python3 s3_scene.py
echo ALLDONE >> r3_progress.txt
