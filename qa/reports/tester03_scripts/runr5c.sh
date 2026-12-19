#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4/v9b
P=r5_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r5_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_B $P; do sleep 5; done
T03HOLD=2200 run fallc1280 600 python3 s5c_fall.py 1280 720
T03HOLD=2200 run fallc844 600 python3 s5c_fall.py 844 390
echo ALLDONE_C >> $P
