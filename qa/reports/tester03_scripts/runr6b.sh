#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r5
P=r6_progress.txt
run() { local n=$1; shift; local to=$1; shift; for a in 1 2 3; do timeout $to "$@" > r6_$n.out 2>&1 && break; sleep 20; done; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE $P; do sleep 5; done
run parked 900 python3 s7_parked.py
T03HOLD=2200,6000 run hint1280 900 python3 s5b_fall.py 1280 720
T03HOLD=2200,6000 run hint844 900 python3 s5b_fall.py 844 390
T03HOLD=2200 run fall1280 600 python3 s5c_fall.py 1280 720
T03HOLD=2200 run fall844 600 python3 s5c_fall.py 844 390
echo ALLDONE_B >> $P
