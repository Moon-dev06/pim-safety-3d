import sys, os
from PIL import Image, ImageDraw
# sheet.py out.jpg W cols label1=dir1 label2=dir2 ... -- names
args = sys.argv[1:]; out = args[0]; W = int(args[1]); i = args.index('--')
cols = [a.split('=', 1) for a in args[2:i]]; names = args[i + 1:]
rows = []
for n in names:
    ims = []
    for lab, d in cols:
        p = d if d.endswith(('.png', '.jpg')) else os.path.join(d, n + '.png')
        if not os.path.exists(p) and os.path.exists(p[:-4] + '.jpg'): p = p[:-4] + '.jpg'
        im = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, W * 3 // 4), 'gray')
        im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
        d_ = ImageDraw.Draw(im); d_.rectangle([0, 0, W, 16], fill=(0, 0, 0)); d_.text((4, 2), f'{lab} {n}', fill=(255, 255, 0))
        ims.append(im)
    h = max(x.height for x in ims); row = Image.new('RGB', (W * len(ims), h), 'white')
    for k, x in enumerate(ims): row.paste(x, (k * W, 0))
    rows.append(row)
H = sum(r.height for r in rows); S = Image.new('RGB', (rows[0].width, H), 'white'); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(out, quality=88); print(out, S.size)
