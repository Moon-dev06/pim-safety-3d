# วาดกรอบแดง + ภาพขยาย 2 เท่าของแต่ละกรอบต่อด้านขวา: python3 annot.py in out "x0,y0,x1,y1[,label]" ...
import sys
from PIL import Image, ImageDraw
src, out, boxes = sys.argv[1], sys.argv[2], sys.argv[3:]
im = Image.open(src).convert('RGB'); W, H = im.size
bs = []
for b in boxes:
    p = b.split(','); bs.append((list(map(int, p[:4])), ','.join(p[4:]) if len(p) > 4 else ''))
zooms = []
for (x0, y0, x1, y1), lab in bs:
    z = im.crop((x0, y0, x1, y1)); f = min(3.0, max(1.0, min(H / max(1, len(bs)) / (y1 - y0), 640 / (x1 - x0))))
    zooms.append(z.resize((int((x1 - x0) * f), int((y1 - y0) * f))))
zw = max([z.size[0] for z in zooms] + [0])
S = Image.new('RGB', (W + zw + (8 if zw else 0), max(H, sum(z.size[1] + 8 for z in zooms))), 'white')
d0 = ImageDraw.Draw(im)
for i, ((x0, y0, x1, y1), lab) in enumerate(bs):
    for k in range(3): d0.rectangle((x0 - k, y0 - k, x1 + k, y1 + k), outline=(255, 0, 0))
    d0.text((x0 + 3, max(0, y0 - 14)), lab or str(i + 1), fill=(255, 0, 0))
S.paste(im, (0, 0)); y = 0; d = ImageDraw.Draw(S)
for i, z in enumerate(zooms):
    S.paste(z, (W + 8, y)); d.rectangle((W + 8, y, W + 8 + z.size[0] - 1, y + z.size[1] - 1), outline=(255, 0, 0), width=3)
    d.text((W + 12, y + 3), bs[i][1] or str(i + 1), fill=(255, 0, 0)); y += z.size[1] + 8
S.save(out, quality=90)
