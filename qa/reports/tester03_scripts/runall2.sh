#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
while pgrep -f "s1_main.py 844" >/dev/null; do sleep 5; done
pkill -f chrome; sleep 2
timeout 1800 python3 s1_clips.py > log_clips.out 2>&1
pkill -f chrome; sleep 2
timeout 900 python3 s2_orbit.py > log_s2.out 2>&1
pkill -f chrome; sleep 2
timeout 600 python3 s3_scene.py > log_s3.out 2>&1
echo ALLDONE >> log_s3.out
