#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r2
kt(){ for c in $(pgrep -P $1); do kt $c; done; kill $1 2>/dev/null; }
until [ -d $T03IMG/desk/clip_C ] || grep -q "END clips" r2_progress.txt; do sleep 2; done
pkill -f runr2d.sh; for p in $(pgrep -f "s1r2_clips.py"); do kt $p; done; sleep 3
echo "KILLED clips after B $(date +%T)" >> r2_progress.txt
run() { local n=$1; shift; timeout $1 "${@:2}" > r2_$n.out 2>&1 || { echo RETRY >> r2_$n.out; timeout $1 "${@:2}" >> r2_$n.out 2>&1; }; echo "END $n $(date +%T)" >> r2_progress.txt; }
run s2 900 python3 s2_orbit.py
run s3 600 python3 s3_scene.py
run clips2 1500 python3 s1r2_clips2.py
echo ALLDONE >> r2_progress.txt
