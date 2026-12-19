cd /home/claude/pim-3d/qa/dev02/r8
EX="lamp_deck:-5.5,-48,1.6,1.5,-32,13,75;opp_0:19.6,0,1.45,19.6,-60,1.8,90;opp_m40:19.6,-40,1.45,21,-100,1.8,90;opp_140:19.6,150,1.45,23,120,3,80;air_road:-3,-60,28,-3,60,0,90;ride_m112:-1.6,-112,1.45,-1.4,-52,1.6,90"
python3 ../r6/rcam.py -- load=../r7/v11c.blend out=R/v11c cams=opp_0,opp_m40,opp_140,air_road,ride_m112,l_air res=560 samples=12 "extra=$EX" > R_v11c_b.log 2>&1
python3 ../r6/rcam.py -- load=v11d.blend out=R/v11d cams=lamp_deck,sv_back,ride_m112 res=560 samples=12 "extra=$EX" > R_v11d_b.log 2>&1
echo RDONE > r_done.txt
python3 ../r6b/cop3.py -- load=v11d.blend out=cop_v11d.json > cop_v11d.log 2>&1
echo CDONE > c_done.txt
cd /mnt/user-data/outputs/pim3d_render
for k in 1 2; do
  rm -rf /home/claude/pim-3d/qa/dev02/r8/exp_$k
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t0; python3 export_game_v11c.py -- build=build_junction_v11d.py samples=1 tex=64 light=pm160 env=/home/claude/render/env osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json out=/home/claude/pim-3d/qa/dev02/r8/exp_$k > /home/claude/pim-3d/qa/dev02/r8/exp_$k.log 2>&1
  date +%s > /home/claude/pim-3d/qa/dev02/r8/exp_$k.t1
done
echo ALLDONE > /home/claude/pim-3d/qa/dev02/r8/exp_done.txt
