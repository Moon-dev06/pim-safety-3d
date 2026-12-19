# tester02 r7: REAL | GAME r6b(v10) | GAME r7 (v11c) side by side
from PIL import Image, ImageDraw, ImageFont
import os
D='/home/claude/pim-3d/qa/reports/img/tester02_r7/'; R='/home/claude/pim-3d/qa/ref/'; P6='/home/claude/pim-3d/qa/reports/img/tester02_r6/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
for n in ['sv_forward','sv_left','sv_65r','sv_150','sv_65','sv_back','sv_tyreplus','sv_uturn']:
    ims=[('REAL Street View '+n, Image.open(R+f'streetview_{n}.jpg').convert('RGB').resize((960,720)))]
    for pfx in ['h_','g_']:
        if os.path.exists(P6+f'{pfx}{n}.png'): ims.append(('GAME r6 v10 ('+pfx[0]+')', Image.open(P6+f'{pfx}{n}.png').convert('RGB').resize((960,720)))); break
    ims.append(('GAME r7 v11c', Image.open(D+f'g_{n}.png').convert('RGB').resize((960,720))))
    c=Image.new('RGB',(970*len(ims),760),'white'); d=ImageDraw.Draw(c)
    for i,(t,im) in enumerate(ims):
        c.paste(im,(970*i,40)); d.text((970*i+10,8),t,fill='black',font=F)
    c.save(D+f'sbs_{n}.jpg',quality=86)
print('ok')
