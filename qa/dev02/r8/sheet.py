import sys, os
from PIL import Image, ImageDraw
R = '/home/claude/pim-3d/qa/dev02/r8/R/'; REF = '/home/claude/pim-3d/qa/ref/streetview_%s.jpg'
OUT = '/home/claude/pim-3d/qa/reports/img/dev02_r8/'
def row(cam, W=560):
    ims = []
    if os.path.exists(REF % cam): ims.append(('REAL ' + cam, Image.open(REF % cam).convert('RGB').resize((W, 420))))
    for v in ('v11c', 'v11d'):
        p = R + v + '/' + cam + '.png'
        if os.path.exists(p):
            im = Image.open(p).convert('RGB'); ims.append((f'{v} {cam}', im.resize((W, int(im.height * W / im.width)))))
    H = max(i.height for _, i in ims); c = Image.new('RGB', (W * len(ims) + 6 * (len(ims) - 1), H + 22), 'white'); d = ImageDraw.Draw(c)
    for k, (t, i) in enumerate(ims):
        c.paste(i, (k * (W + 6), 22)); d.text((k * (W + 6) + 4, 4), t, fill='black')
    return c
for name, cams in [a.split('=') for a in sys.argv[1:]]:
    rs = [row(c) for c in cams.split(',')]
    W = max(r.width for r in rs); c = Image.new('RGB', (W, sum(r.height + 6 for r in rs)), 'white'); y = 0
    for r in rs: c.paste(r, (0, y)); y += r.height + 6
    c.save(OUT + name + '.jpg', quality=85); print(name, c.size)
