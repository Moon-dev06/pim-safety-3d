#!/bin/bash
# tester03 r2 — ทีละ Chrome (ไม่ pkill chrome ของคนอื่น)
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r2
run() { local n=$1; shift; timeout $1 "${@:2}" > r2_$n.out 2>&1 || { echo RETRY >> r2_$n.out; timeout $1 "${@:2}" >> r2_$n.out 2>&1; }; echo "END $n $(date +%T)" >> r2_progress.txt; }
echo "START $(date +%T)" > r2_progress.txt
FL=1 run phoneFL 1500 python3 s1r2.py 844 390 phoneFL clipA
run clips 1500 python3 s1r2_clips.py
run s2 900 python3 s2_orbit.py
run s3 600 python3 s3_scene.py
run desk 1500 python3 s1r2.py 1280 720 desk
echo ALLDONE >> r2_progress.txt
