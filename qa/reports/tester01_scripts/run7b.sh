cd /home/claude/pim-3d/qa/reports/tester01_scripts
# ทำซ้ำได้ 3 ครั้งถ้า chrome ล่ม (เครื่องทดสอบใช้ร่วมกับ agent อื่น หน่วยความจำไม่พอ -> GPU process ถูก kill -> context lost -> เกม reload)
r() { log=$1; shift; for i in 1 2 3; do timeout 2400 python3 "$@" > logs_r7/$log.log 2>&1; if ! grep -q "Traceback\|ABORT" logs_r7/$log.log; then break; fi; cp logs_r7/$log.log logs_r7/$log.fail$i.log; sleep 20; done; }
for job in "$@"; do case $job in
 flow) r flow t7_flow.py ;; flowm) r flow_m t7_flow.py land ;; flow2) r flow2 t7_flow2.py ;; flow2m) r flow2_m t7_flow2.py land ;; mid) r drive_mid t7_drive.py mid ;; left) r drive_left t7_drive.py left ;; right) r drive_right t7_drive.py right ;;
 vis) r vis t7_vis.py ;; smokeL) r smoke_land t7_smoke.py land ;; smokeP) r smoke_port t7_smoke.py port ;; *) r $job $job.py ;; esac; done
echo DONE > logs_r7/run7b.done
