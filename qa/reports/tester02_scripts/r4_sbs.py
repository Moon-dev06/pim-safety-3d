from PIL import Image, ImageDraw, ImageFont
import os,sys
D='/home/claude/pim-3d/qa/reports/img/tester02_r4/'; R='/home/claude/pim-3d/qa/ref/'; P='/home/claude/pim-3d/qa/reports/img/tester02_r3/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
for n in ['sv_forward','sv_left','sv_65r','sv_150','sv_65','sv_back','sv_tyreplus','sv_uturn']:
    if not os.path.exists(D+f'game_{n}.png'): continue
    a=Image.open(R+f'streetview_{n}.jpg').convert('RGB').resize((960,720))
    b=Image.open(D+f'game_{n}.png').convert('RGB')
    c=Image.new('RGB',(1930,760),'white'); c.paste(a,(0,40)); c.paste(b,(970,40))
    d=ImageDraw.Draw(c); d.text((10,8),f'REAL (Street View) {n}',fill='black',font=F); d.text((980,8),f'GAME r4 v8b {n}',fill='black',font=F)
    for i in range(1,10):
        for x0 in (0,970): d.line([(x0+96*i,40),(x0+96*i,52)],fill='red',width=2)
    c.save(D+f'sbs_{n}.jpg',quality=88)
print('ok')
