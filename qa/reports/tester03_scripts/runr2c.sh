#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r2
until grep -q "ALLDONE" r2_progress.txt; do sleep 3; done
timeout 400 python3 s5_overspeed.py > r2_s5.out 2>&1; echo "END s5 $(date +%T)" >> r2_progress.txt
timeout 400 python3 s6_hotspots.py > r2_s6.out 2>&1; echo "END s6 $(date +%T)" >> r2_progress.txt
