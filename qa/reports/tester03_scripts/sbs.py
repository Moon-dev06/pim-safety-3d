# ภาพจริง | เกม ข้างกัน: python3 sbs.py name...
import sys
from PIL import Image, ImageDraw
R='/home/claude/pim-3d/qa/ref/streetview_%s.jpg'; G='/home/claude/pim-3d/qa/reports/img/tester03_r2/scene/%s.jpg'; O='/home/claude/pim-3d/qa/reports/img/tester03_r2/ev/sbs_%s.jpg'
for n in sys.argv[1:]:
    a=Image.open(R%n.replace('sv_','sv_')).convert('RGB'); b=Image.open(G%n).convert('RGB')
    h=480; a=a.resize((int(a.size[0]*h/a.size[1]),h)); b=b.resize((int(b.size[0]*h/b.size[1]),h))
    S=Image.new('RGB',(a.size[0]+b.size[0]+6,h+18),'white'); S.paste(a,(0,18)); S.paste(b,(a.size[0]+6,18))
    d=ImageDraw.Draw(S); d.text((4,3),'Street View (จริง) '+n,fill='red'); d.text((a.size[0]+10,3),'เกม dist-real',fill='red'); S.save(O%n,quality=88)
