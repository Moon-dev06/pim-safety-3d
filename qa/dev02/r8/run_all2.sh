cd /home/claude/pim-3d/qa/dev02/r8
python3 ../r6/rcam.py -- build=/mnt/user-data/outputs/pim3d_render/build_junction_v11d.py blend=/home/claude/pim-3d/qa/dev02/r8/v11d.blend > build4.log 2>&1
python3 ../r6b/cop3.py -- load=v11d.blend out=cop_v11d.json > cop_v11d.log 2>&1
echo CDONE > c_done.txt
cd /mnt/user-data/outputs/pim3d_render
for k in 1 2; do
  rm -rf /home/claude/pim-3d/qa/dev02/r8/exp_$k
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t0; python3 export_game_v11c.py -- build=build_junction_v11d.py samples=1 tex=64 light=pm160 env=/home/claude/render/env osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json out=/home/claude/pim-3d/qa/dev02/r8/exp_$k > /home/claude/pim-3d/qa/dev02/r8/exp_$k.log 2>&1
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t1
done
echo ALLDONE > /home/claude/pim-3d/qa/dev02/r8/exp_done.txt
