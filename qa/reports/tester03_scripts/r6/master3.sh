#!/bin/bash
cd /home/claude/pim-3d/qa/reports/tester03_scripts/r6
export T03IMG=/home/claude/pim-3d/qa/reports/img/tester03_r6 T03TO=900000
P=master_progress.txt
echo "START3 $(date +%T) build real-BC44EWCc" >> $P
timeout 2400 python3 pick6.py povM_Y-1 vm_lean rear chase plr_helmet > pick.out 2>&1; echo "pick1 $? $(date +%T)" >> $P
for i in 1 2 3; do timeout 2400 python3 v6_scene.py > vis_scene3_$i.out 2>&1; echo "scene3 $i $? $(date +%T)" >> $P; done
./runsweep.sh clip wide; echo "sweep clip wide done $(date +%T)" >> $P
timeout 2400 python3 v6_rider.py 844 390 phoneL2 > vis_rider_phoneL2.out 2>&1; echo "phoneL2 $? $(date +%T)" >> $P
T03HOLD=2200 timeout 1200 python3 s5c_fall.py 1280 720 > vis_fall1280.out 2>&1; echo "fall $? $(date +%T)" >> $P
timeout 2400 python3 pick6.py clip wide > pick2.out 2>&1; echo "pick2 $? $(date +%T)" >> $P
./runsweep.sh povR; echo "sweep povR done $(date +%T)" >> $P
echo ALLDONE3 $(date +%T) >> $P
