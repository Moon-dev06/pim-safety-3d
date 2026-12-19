import sys
from PIL import Image, ImageDraw
D=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3].split(',')
rows=[]
for n in names:
    a=Image.open(f'/home/claude/pim-3d/qa/ref/streetview_{n}.jpg').convert('RGB').resize((480,360))
    b=Image.open(f'{D}/{n}.png').convert('RGB').resize((480,360))
    c=Image.new('RGB',(970,380),'white'); c.paste(a,(0,20)); c.paste(b,(490,20))
    d=ImageDraw.Draw(c); d.text((5,3),f'REAL {n}',fill='black'); d.text((495,3),f'v7 render (Cycles CPU, ev=0) {n}',fill='black'); rows.append(c)
im=Image.new('RGB',(970,380*len(rows)),'white')
for i,r in enumerate(rows): im.paste(r,(0,380*i))
im.save(out,quality=88)
