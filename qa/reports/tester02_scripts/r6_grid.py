# usage: r6_grid.py out.jpg name1 name2 ... (files g_<name>.png or explicit paths) ; 2 columns
import sys
from PIL import Image, ImageDraw, ImageFont
D='/home/claude/pim-3d/qa/reports/img/tester02_r6/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
out=sys.argv[1]; ns=sys.argv[2:]; W=800; cols=2
ims=[]
for n in ns:
    p=n if n.endswith('.png') or n.endswith('.jpg') else D+'g_'+n+'.png'
    im=Image.open(p).convert('RGB'); h=int(im.height*W/im.width); ims.append((n.split('/')[-1],im.resize((W,h))))
H=max(i.height for _,i in ims)+34; rows=(len(ims)+cols-1)//cols
c=Image.new('RGB',(W*cols+10,H*rows),'white'); d=ImageDraw.Draw(c)
for k,(t,im) in enumerate(ims):
    x=(k%cols)*(W+10); y=(k//cols)*H; c.paste(im,(x,y+30)); d.text((x+6,y+4),t,fill='black',font=F)
c.save(D+out,quality=85)
