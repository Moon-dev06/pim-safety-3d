cd /home/claude/pim-3d/qa/dev02/r8
EX="lamp_med:-2.4,-150,1.6,0.5,-132,7.5,70;lamp_deck:-5.5,-48,1.6,1.5,-32,13,75;sig150_tele:-3.0,-150,2.4,-2.0,-170,3.4,50;stop_fwd:-2.4,-2,1.5,-6,60,2.2,90;beyond_60:-1.6,60,1.45,-2,120,1.8,90;beyond_100:-1.6,100,1.45,-3,160,1.8,90;beyond_140:-1.6,140,1.45,-3,200,1.8,90;opp_0:19.6,0,1.45,19.6,-60,1.8,90;opp_m40:19.6,-40,1.45,21,-100,1.8,90;opp_140:19.6,150,1.45,23,120,3,80;air_road:-3,-60,28,-3,60,0,90;ride_m112:-1.6,-112,1.45,-1.4,-52,1.6,90"
CAMS=sv_65,sv_back,sv_150,sv_forward,sv_65r,sv_tyreplus,sv_uturn,lamp_med,lamp_deck,sig150_tele,stop_fwd,beyond_60,beyond_100,beyond_140,opp_0,opp_m40,opp_140,air_road,ride_m112,l_air
python3 ../r6/rcam.py -- load=v11d.blend out=R/v11d cams=$CAMS res=560 samples=12 "extra=$EX" > R_v11d.log 2>&1
python3 ../r6/rcam.py -- load=../r7/v11c.blend out=R/v11c cams=$CAMS res=560 samples=12 "extra=$EX" > R_v11c.log 2>&1
echo RDONE > r_done.txt
