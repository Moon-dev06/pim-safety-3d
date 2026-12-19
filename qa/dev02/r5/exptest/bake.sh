#!/bin/bash
cd /mnt/user-data/outputs/pim3d_render
T=/home/claude/pim-3d/qa/dev02/r5/exptest
rm -rf $T/bk9 $T/bk10
python3 export_game.py -- build=build_junction_v9.py samples=16 tex=1024 out=$T/bk9 env=/home/claude/render/env only=chunk_C0,chunk_L0 canon=0 > $T/bk9.log 2>&1
python3 export_game.py -- build=build_junction_v10.py samples=16 tex=1024 out=$T/bk10 env=/home/claude/render/env only=chunk_C0,chunk_L0 > $T/bk10.log 2>&1
python3 export_game.py -- build=build_junction_v10.py samples=16 tex=1024 out=$T/bk10 env=/home/claude/render/env only=chunk_C0,chunk_L0 resume=1 > $T/bk10r.log 2>&1
echo BAKEDONE
