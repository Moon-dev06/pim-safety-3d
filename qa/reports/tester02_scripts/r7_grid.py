# usage: r7_grid.py out.jpg name1,name2,... [cols] [width]
import sys
from PIL import Image, ImageDraw, ImageFont
D='/home/claude/pim-3d/qa/reports/img/tester02_r7/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
ns=sys.argv[2].split(','); cols=int(sys.argv[3]) if len(sys.argv)>3 else 2; W=int(sys.argv[4]) if len(sys.argv)>4 else 960
ims=[]
for n in ns:
    im=Image.open(D+f'g_{n}.png').convert('RGB'); h=int(im.height*W/im.width); ims.append((n,im.resize((W,h))))
H=max(i.height for _,i in ims); rows=(len(ims)+cols-1)//cols
c=Image.new('RGB',(cols*(W+6),rows*(H+6)),'white'); d=ImageDraw.Draw(c)
for k,(n,im) in enumerate(ims):
    x=(k%cols)*(W+6); y=(k//cols)*(H+6); c.paste(im,(x,y)); d.rectangle([x,y,x+len(n)*14+10,y+28],fill='black'); d.text((x+5,y+2),n,fill='yellow',font=F)
c.save(D+sys.argv[1],quality=85)
