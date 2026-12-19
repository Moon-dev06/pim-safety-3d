cd /home/claude/pim-3d/qa/reports/tester01_scripts
timeout 1500 python3 t7_drive.py mid > logs_r7/drive_mid.log 2>&1
timeout 1200 python3 t7_hmap.py > logs_r7/hmap.log 2>&1
timeout 2400 python3 t7_flow.py > logs_r7/flow.log 2>&1
timeout 1500 python3 t7_drive.py left > logs_r7/drive_left.log 2>&1
echo DONE > logs_r7/run7a.done
timeout 1800 python3 t7_vis.py > logs_r7/vis.log 2>&1
