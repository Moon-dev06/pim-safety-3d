#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4
P=r4_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r4_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_D $P; do sleep 5; done
T03HOLD=2800,380,120 run creep2 900 python3 s9_creep.py 1280 720 creep_X-3 -3.0
echo ALLDONE_E >> $P
