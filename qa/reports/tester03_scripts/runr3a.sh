#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r3
export T03HOLD=2800,1200,380,120
run() { local n=$1; shift; timeout $1 "${@:2}" > r3_$n.out 2>&1; echo "END $n $? $(date +%T)" >> r3_progress.txt; }
echo "START $(date +%T)" > r3_progress.txt
run desk 1500 python3 s1r3.py 1280 720 desk
run phone 1500 python3 s1r3.py 844 390 phone
echo ALLDONE_A >> r3_progress.txt
