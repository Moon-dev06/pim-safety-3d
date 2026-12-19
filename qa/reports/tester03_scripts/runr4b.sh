#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4
P=r4_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r4_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE $P; do sleep 5; done
T03HOLD=2200,6000 run fall1280 900 python3 s5b_fall.py 1280 720
T03HOLD=2200,6000 run fall844 900 python3 s5b_fall.py 844 390
T03NOMEM=1 run nomem 900 python3 s0_title.py 1280 720
echo ALLDONE_B >> $P
