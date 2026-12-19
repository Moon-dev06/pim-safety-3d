from PIL import Image, ImageDraw, ImageFont
import os
D='/home/claude/pim-3d/qa/reports/img/tester02_r2/'; R='/home/claude/pim-3d/qa/ref/'
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
except: F=None
for n in ['sv_forward','sv_left','sv_65r','sv_150','sv_65','sv_back','sv_tyreplus','sv_uturn']:
    a=Image.open(R+f'streetview_{n}.jpg').convert('RGB').resize((960,720))
    b=Image.open(D+f'game_{n}_960x720.png').convert('RGB')
    c=Image.new('RGB',(1930,760),'white'); c.paste(a,(0,40)); c.paste(b,(970,40))
    d=ImageDraw.Draw(c); d.text((10,8),f'REAL (Street View) {n}',fill='black',font=F); d.text((980,8),f'GAME (dist-real) {n}',fill='black',font=F)
    c.save(D+f'sbs_{n}.jpg',quality=88)
print('ok')
