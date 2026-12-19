#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r4
P=r4_progress.txt
run() { local n=$1; shift; local to=$1; shift; timeout $to "$@" > r4_$n.out 2>&1; echo "END $n $? $(date +%T)" >> $P; }
until grep -q ALLDONE_C $P; do sleep 5; done
run ctx 600 python3 s10_ctx.py
SEGY=-136 SEGN=16 ENDY=-80 T03HOLD=2800,1200,380,120 run deskB 1800 python3 s1r4.py 1280 720 deskB
SEGY=-82 SEGN=43 ENDY=-30 T03HOLD=2800,1200,380,120 run deskC 1800 python3 s1r4.py 1280 720 deskC
SEGY=-32 SEGN=67 T03HOLD=2800,1200,380,120 run deskD 2400 python3 s1r4.py 1280 720 deskD
echo ALLDONE_D >> $P
