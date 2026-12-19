from PIL import Image, ImageDraw, ImageFont
import sys, os
O='/home/claude/pim-3d/qa/reports/img/dev02_r6b'
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
except: F=None
def sheet(rows, name, la, lb, da, db):
    ims=[]
    for r,lab in rows:
        a=Image.open(f'{da}/{r}.png').convert('RGB'); b=Image.open(f'{db}/{r}.png').convert('RGB')
        w,h=a.size; s=Image.new('RGB',(2*w+6,h),'white'); s.paste(a,(0,0)); s.paste(b,(w+6,0))
        d=ImageDraw.Draw(s)
        for x,t in ((0,f'{la} {lab}'),(w+6,f'{lb} {lab}')):
            d.rectangle((x,0,x+d.textlength(t,font=F)+10,20),fill='black'); d.text((x+5,2),t,fill='yellow',font=F)
        ims.append(s)
    W=max(i.size[0] for i in ims); H=sum(i.size[1]+4 for i in ims)
    S=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: S.paste(i,(0,y)); y+=i.size[1]+4
    S.save(f'{O}/{name}.jpg',quality=88); print(name,S.size)
ZF=[('zf1','ZF-1 os shopfront Y-110'),('zf2','ZF-2 median curb Y-92'),('zf3a','ZF-3 nose Y10'),('zf3b','ZF-3 booth nose Y32')]
ZF2=[('zf4','ZF-4 cafe fins'),('zf5','ZF-5 blue panel X-56'),('zf6','ZF-6 bike shop Y-26.5'),('zf7','weeds/curb + stop line')]
sheet(ZF,'zf_a','BEFORE(pre6b)','AFTER(6b)','R/before','R/after')
sheet(ZF2,'zf_b','BEFORE(pre6b)','AFTER(6b)','R/before','R/after')
LN=[('ln_air_ut','air U-turn'),('ln_air_s','air Y-120..-60'),('ln_air_3','air 3-lane Y138-165')]
LN2=[('ln_opp_pov','oncoming lane2 POV Y95'),('ln_stop_r','opp stop line Y34'),('pov_stop','player at stop line')]
LN3=[('sv_uturn','sv_uturn'),('sv_tyreplus','sv_tyreplus'),('clipC','clip C cam')]
sheet(LN,'lane_a','3 lanes(before)','OSM lanes(after)','R/lane_before','R/after')
sheet(LN2,'lane_b','3 lanes(before)','OSM lanes(after)','R/lane_before','R/after')
sheet(LN3,'lane_c','3 lanes(before)','OSM lanes(after)','R/lane_before','R/after')
