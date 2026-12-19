#!/bin/bash
cd /mnt/user-data/outputs/pim3d_render
for r in a b; do
  O=/home/claude/pim-3d/qa/dev02/r5/exptest/$r; rm -rf $O
  python3 export_game.py -- build=build_junction_v10.py samples=1 tex=512 out=$O env=/home/claude/render/env only=chunk_L-1,chunk_C-1,chunk_L-2,chunk_C-2 uvcache=0 > $O.log 2>&1
done
echo ALLDONE
