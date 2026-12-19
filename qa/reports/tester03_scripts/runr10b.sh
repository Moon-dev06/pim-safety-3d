#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5c
P=r10_progress.txt
until grep -q ALLDONE $P; do sleep 10; done
timeout 600 python3 s16_hintback.py 1280 720 > r10_hint.out 2>&1; echo "END hint $? $(date +%T)" >> $P
echo ALLDONE_B >> $P
