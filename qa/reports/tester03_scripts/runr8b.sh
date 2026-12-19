#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r8_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r8_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q "END fx844" $P; do sleep 10; done
run glow1280 900 python3 s14_glow.py 1280 720
echo GLOWDONE >> $P
