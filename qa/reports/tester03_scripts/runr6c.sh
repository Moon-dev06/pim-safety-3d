#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r6_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r6_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_B $P; do sleep 5; done
run s2b 1500 python3 s2_orbit.py
echo ALLDONE_C >> $P
