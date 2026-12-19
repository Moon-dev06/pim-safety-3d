#!/bin/bash
cd /home/claude/pim-3d/qa/dev02/r5
B=/mnt/user-data/outputs/pim3d_render/build_junction_v10.py
python3 rcam.py -- build=$B blend=$PWD/v10final.blend > build_v10final.log 2>&1
python3 rcam.py -- build=$B blend=$PWD/v10l9.blend b_light=v9 > build_v10l9.log 2>&1
C=sv_uturn,sv_forward,sv_left,sv_back,sv_65,sv_65r,sv_150,sv_tyreplus,police_close,police_v,nose_far,uturn_from_far,tp_line,sv150_sign,pov_112L,r_y180,r_y220,l_air,r_air,jump_air150,pov_stop,chase,clipC,sv_uturn_fit
python3 rcam.py -- load=v10final.blend out=F/v10 cams=$C res=480 samples=8 > F_v10.log 2>&1
python3 rcam.py -- load=v10l9.blend out=F/v10l9 cams=$C res=480 samples=8 > F_v10l9.log 2>&1
python3 rcam.py -- load=v9.blend out=F/v9 cams=$C res=480 samples=8 > F_v9.log 2>&1
python3 lt.py -- load=v10final.blend out=F/v10_160 cams=sv_uturn,sv_forward,sv_65,sv_150,sv_tyreplus,pov_stop,chase,clipC,sv_left,sv_back res=480 samples=8 sun_az=160 sun_e=7.5 sky_s=1.7 > F_v10_160.log 2>&1
python3 lt.py -- load=v10final.blend out=F/v10 cams=top_shadow res=480 samples=8 hidedeck=1 > F_top.log 2>&1
python3 lt.py -- load=v10final.blend out=F/v10_160 cams=top_shadow res=480 samples=8 hidedeck=1 sun_az=160 sun_e=7.5 sky_s=1.7 > F_top160.log 2>&1
python3 lt.py -- load=v9.blend out=F/v9 cams=top_shadow res=480 samples=8 hidedeck=1 sun_el=60 > F_top9.log 2>&1
echo FINALDONE
