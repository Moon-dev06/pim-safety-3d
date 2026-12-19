#!/bin/bash
# wait until no other chrome in shared cgroup, then run; retry up to 4 times
for i in 1 2 3 4 5 6; do
  for w in $(seq 1 60); do pgrep -f "chrome-linux64/chrome" >/dev/null || break; sleep 5; done
  "$@" > /tmp/t02_run.out 2>&1 && { grep -v "GL Driver\|^  " /tmp/t02_run.out | tail -15; exit 0; }
  echo "try $i failed: $(grep -o 'Error: .*' /tmp/t02_run.out | head -1)"
done
exit 1
