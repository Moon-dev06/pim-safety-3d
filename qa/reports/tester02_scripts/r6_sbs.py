# tester02 r6: REAL | GAME r5d (v9) | GAME r6 (v10) side by side
from PIL import Image, ImageDraw, ImageFont
import os, sys
D='/home/claude/pim-3d/qa/reports/img/tester02_r6/'; R='/home/claude/pim-3d/qa/ref/'; P5='/home/claude/pim-3d/qa/reports/img/tester02_r5/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
for n in ['sv_forward','sv_left','sv_65r','sv_150','sv_65','sv_back','sv_tyreplus','sv_uturn']:
    if not os.path.exists(D+f'g_{n}.png'): continue
    ims=[('REAL Street View '+n, Image.open(R+f'streetview_{n}.jpg').convert('RGB').resize((960,720)))]
    if os.path.exists(P5+f'r5d_{n}.png'): ims.append(('GAME r5d v9', Image.open(P5+f'r5d_{n}.png').convert('RGB').resize((960,720))))
    ims.append(('GAME r6 v10 pm160', Image.open(D+f'g_{n}.png').convert('RGB')))
    c=Image.new('RGB',(970*len(ims),760),'white'); d=ImageDraw.Draw(c)
    for i,(t,im) in enumerate(ims):
        c.paste(im,(970*i,40)); d.text((970*i+10,8),t,fill='black',font=F)
        for k in range(1,10): d.line([(970*i+96*k,40),(970*i+96*k,52)],fill='red',width=2)
    c.save(D+f'sbs_{n}.jpg',quality=86)
print('ok')
