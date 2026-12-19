cd /mnt/user-data/outputs/pim3d_render
O=/home/claude/pim-3d/qa/dev02/r7
python3 export_game.py -- build=build_junction_v11.py samples=16 tex=1024 light=pm160 env=/home/claude/render/env osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json only=chunk_R2,chunk_C-3,chunk_L-1 out=$O/lm_v11 > $O/lm_v11.log 2>&1
python3 export_game_v11c.py -- build=build_junction_v11c.py samples=16 tex=1024 light=pm160 env=/home/claude/render/env osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json only=chunk_R2,chunk_C-3,chunk_L-1 out=$O/lm_v11c > $O/lm_v11c.log 2>&1
echo LMDONE > $O/lm_done.txt
