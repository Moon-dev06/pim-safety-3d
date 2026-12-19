#!/bin/bash
# tester03 r6 — รันทุกอย่างทีละงาน (เครื่องหน่วยความจำจำกัด ห้ามรันซ้อน)
cd /home/claude/pim-3d/qa/reports/tester03_scripts/r6
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r6 T03TO=900000
P=master_progress.txt
vis() { local n=$1; shift; local to=$1; shift; for i in 1 2; do timeout $to "$@" > vis_$n.out 2>&1; rc=$?; echo "END $n try$i rc=$rc $(date +%T)" >> $P; [ $rc = 0 ] && break; done; }
echo "START $(date +%T)" >> $P
./runsweep.sh pov; echo "sweep pov done $(date +%T)" >> $P
vis rider_desk 2400 python3 v6_rider.py 1280 720 desk
./runsweep.sh vm plr; echo "sweep vm plr done $(date +%T)" >> $P
vis scene 3600 python3 v6_scene.py
vis rider_phoneL 2400 python3 v6_rider.py 844 390 phoneL
vis rider_phoneP 2400 python3 v6_rider.py 390 844 phoneP
GAMEONLY=1 CDT=0.5 T03HOLD=2800 vis clips_desk 5400 python3 s1r4_clips.py 1280 720 desk 1.5 -9
./runsweep.sh rear chase clip wide; echo "sweep rest done $(date +%T)" >> $P
T03HOLD=2200 vis fall1280 1200 python3 s5c_fall.py 1280 720
GAMEONLY=1 CDT=0.5 T03HOLD=2800 vis clips_phone 5400 python3 s1r4_clips.py 844 390 phone 1.5 -9
T03HOLD=2800 vis hs844 1200 python3 s6r4.py 844 390
./runsweep.sh povR; echo "sweep povR done $(date +%T)" >> $P
echo ALLDONE $(date +%T) >> $P
