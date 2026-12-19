cd /mnt/user-data/outputs/pim3d_render
for k in 1 2; do
  rm -rf /home/claude/pim-3d/qa/dev02/r8/exp_$k
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t0; python3 export_game_v11c.py -- build=build_junction_v11d.py samples=1 tex=64 light=pm160 env=/home/claude/render/env osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json out=/home/claude/pim-3d/qa/dev02/r8/exp_$k > /home/claude/pim-3d/qa/dev02/r8/exp_$k.log 2>&1
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t1
done
echo ALLDONE > /home/claude/pim-3d/qa/dev02/r8/exp_done.txt
