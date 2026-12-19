#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r2
run() { local n=$1; shift; timeout $1 "${@:2}" > r2_$n.out 2>&1 || { echo RETRY >> r2_$n.out; timeout $1 "${@:2}" >> r2_$n.out 2>&1; }; echo "END $n $(date +%T)" >> r2_progress.txt; }
while pgrep -f "s1r2.py 844" >/dev/null; do sleep 3; done
echo "END phoneFL $(date +%T)" >> r2_progress.txt
run bFL 600 python3 s4_backupFL.py 844 390 backupFL -5.5
run s6 400 python3 s6_hotspots.py
run clips 1500 python3 s1r2_clips.py
run s2 900 python3 s2_orbit.py
run s3 600 python3 s3_scene.py
run s5 400 python3 s5_overspeed.py
run bFL2 600 python3 s4_backupFL.py 1280 720 backupFL_desk -3.6
run desk 1500 python3 s1r2.py 1280 720 desk
echo ALLDONE >> r2_progress.txt
