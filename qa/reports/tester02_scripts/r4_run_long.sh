#!/bin/bash
# wait until no other chrome on the shared machine, then run; retry once on crash; sample peak chrome RSS
for i in 1 2; do
  for w in $(seq 1 400); do pgrep -f "chrome.*--type=renderer|chrome-linux64/chrome|/opt/google/chrome/chrome" >/dev/null || break; sleep 5; done
  ( peak=0; while sleep 1; do s=$(ps -eo rss,args | grep -i '[c]hrome' | awk '{s+=$1} END{print int(s/1024)}'); [ "${s:-0}" -gt "$peak" ] && peak=$s && echo $peak > /tmp/t02r4_peak; done ) & SP=$!
  "$@" > /tmp/t02r4_run.out 2>&1; rc=$?
  kill $SP 2>/dev/null; echo "peak_chrome_rss_MB=$(cat /tmp/t02r4_peak 2>/dev/null)"; rm -f /tmp/t02r4_peak
  grep -v "GL Driver\|^  " /tmp/t02r4_run.out | tail -30
  [ $rc -eq 0 ] && exit 0
  echo "try $i failed"; dmesg 2>/dev/null | grep -i "out of memory" | tail -2
done
exit 1
