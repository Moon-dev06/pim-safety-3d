#!/bin/bash
# รันกวาดทีละหมวด รีสตาร์ทเบราว์เซอร์ทุก 20 ภาพ (กัน OOM)
cd /home/claude/pim-3d/qa/reports/tester03_scripts/r6
for cat in "$@"; do
  for i in $(seq 1 30); do
    before=$(wc -l < sweep.jsonl 2>/dev/null || echo 0)
    T03TO=900000 MAXV=20 timeout 2400 python3 zsweep6.py $cat 2>&1 | grep -E '^(CONTROL|PARTS|ERR|[a-zA-Z_]+_.* [0-9]+ [0-9]+$)' >> sweep_run.log
    after=$(wc -l < sweep.jsonl)
    echo "$cat pass $i: $before -> $after" >> sweep_run.log
    [ "$after" = "$before" ] && break
  done
done
echo ALLDONE >> sweep_run.log
