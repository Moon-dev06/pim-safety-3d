# python3 cs2.py out.jpg cols maxw files...
import sys
from PIL import Image, ImageDraw
out, c, mw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]; w, h = ims[0].size
r = (len(ims) + c - 1) // c; S = Image.new('RGB', (w * c, h * r), 'white'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % c) * w, (i // c) * h; S.paste(im, (x, y)); d.text((x + 4, y + 4), f.split('/')[-1], fill='red')
S.thumbnail((mw, 99999)); S.save(out, quality=85); print(out, S.size)
