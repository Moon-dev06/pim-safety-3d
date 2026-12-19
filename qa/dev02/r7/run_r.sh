cd /home/claude/pim-3d/qa/dev02/r7
EX="$(cat cams.txt);c1:24,92,1.8,34,101,4,75;c2:24,40,1.8,31,40,3,80;booth_v:1.0,26.0,1.6,6.3,34.0,2.6,80"
CAMS=sv_65,sv_65r,sv_150,sv_left,sv_back,sv_tyreplus,sv_uturn,sv_forward,pov_stop,pov_112L,pov_124,sh_l70,police_close,booth_v,ov_r100,ov_l320,ov_l200,ov_m270,ov_r40,c1,c2,lamp_row,st_view,air_r,air_l,l_air,jump_air150
python3 ../r6/rcam.py -- load=v11c.blend out=R/v11c cams=$CAMS res=560 samples=12 "extra=$EX" > R_v11c.log 2>&1
python3 ../r6/rcam.py -- load=../r6b/v11b2.blend out=R/v11 cams=$CAMS res=560 samples=12 "extra=$EX" > R_v11.log 2>&1
echo RDONE > r_done.txt
