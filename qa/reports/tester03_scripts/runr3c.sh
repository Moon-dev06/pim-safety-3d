#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r3
until grep -q ALLDONE r3_progress.txt; do sleep 3; done
T03HOLD=1200 timeout 600 python3 s5_overspeed.py > r3_s5.out 2>&1; echo "END s5 $(date +%T)" >> r3_progress.txt
echo ALLDONE_C >> r3_progress.txt
