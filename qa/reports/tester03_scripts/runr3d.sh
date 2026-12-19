#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r3
until grep -q ALLDONE_C r3_progress.txt; do sleep 3; done
T03HOLD=2800,380,120 timeout 600 python3 s8_lateral.py 1280 720 lateral_X3.4 3.4 > r3_s8.out 2>&1; echo "END s8 $(date +%T)" >> r3_progress.txt
echo ALLDONE_D >> r3_progress.txt
