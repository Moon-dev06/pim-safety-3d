#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
while pgrep -f "s1_main.py 1280" >/dev/null; do sleep 5; done
timeout 1500 python3 s1_main.py 844 390 phone clipA > log_s1_phone.out 2>&1
pkill -f chrome; sleep 2
timeout 900 python3 s2_orbit.py > log_s2.out 2>&1
pkill -f chrome; sleep 2
timeout 600 python3 s3_scene.py > log_s3.out 2>&1
echo ALLDONE >> log_s3.out
