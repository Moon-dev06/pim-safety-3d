#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts/r6
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r6 T03TO=900000
P=master_progress.txt
vis() { local n=$1; shift; local to=$1; shift; for i in 1 2; do timeout $to "$@" > vis_$n.out 2>&1; rc=$?; echo "END $n try$i rc=$rc $(date +%T)" >> $P; [ $rc = 0 ] && break; done; }
echo "START2 $(date +%T) build 20:22" >> $P
./runsweep.sh plr; echo "sweep plr done $(date +%T)" >> $P
vis scene 3600 python3 v6_scene.py
vis rider_phoneL 2400 python3 v6_rider.py 844 390 phoneL
vis rider_phoneP 2400 python3 v6_rider.py 390 844 phoneP
GAMEONLY=1 CDT=0.5 T03HOLD=2800 vis clips_desk 5400 python3 s1r4_clips.py 1280 720 desk 1.5 -9
./runsweep.sh rear chase clip wide; echo "sweep rest done $(date +%T)" >> $P
T03HOLD=2200 vis fall1280 1200 python3 s5c_fall.py 1280 720
GAMEONLY=1 CDT=0.5 T03HOLD=2800 vis clips_phone 5400 python3 s1r4_clips.py 844 390 phone 1.5 -9
./runsweep.sh povR; echo "sweep povR done $(date +%T)" >> $P
echo ALLDONE $(date +%T) >> $P
timeout 3600 python3 pick6.py povM_Y-15 povM_Y-14 povM_Y-13 povM_Y-12 povM_Y-11 povM_Y-10 povM_Y-1 vm_lean rear chase clip wide povR plr_whole > pick.out 2>&1; echo "pick done $(date +%T)" >> master_progress.txt
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r6 T03TO=900000
for i in 1 2 3; do timeout 2400 python3 v6_scene.py > vis_scene2_$i.out 2>&1; echo "scene2 $i $? $(date +%T)" >> master_progress.txt; done
timeout 2400 python3 v6_rider.py 390 844 phoneP > vis_rider_phoneP2.out 2>&1; echo "phoneP2 $? $(date +%T)" >> master_progress.txt
echo ALLDONE2 >> master_progress.txt
timeout 2400 python3 v6_rider.py 844 390 phoneL2 > vis_rider_phoneL2.out 2>&1; echo "phoneL2 $? $(date +%T)" >> master_progress.txt
