cd /home/claude/pim-3d/qa/dev02/r6b
EX=$(cat cams.txt)
ZF=zf1,zf2,zf3a,zf3b,zf4,zf5,zf6,zf7
LN=ln_air_ut,ln_air_s,ln_air_3,ln_opp_pov,ln_stop_r,pov_stop,sv_uturn,sv_tyreplus,clipC
python3 ../r6/rcam.py -- load=../r6/v11_pre6b.blend out=R/before cams=$ZF res=480 samples=8 "extra=$EX" > R_before.log 2>&1
python3 ../r6/rcam.py -- load=v11b2.blend out=R/after cams=$ZF,$LN res=480 samples=8 "extra=$EX" > R_after.log 2>&1
python3 ../r6/rcam.py -- load=../r6/v11.blend out=R/lane_before cams=$LN res=480 samples=8 "extra=$EX" > R_lane_before.log 2>&1
echo RDONE > r_done.txt
