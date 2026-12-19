# ภาพเทียบ: python3 sbs2.py out.jpg h "label1=path1" "label2=path2" ...  (ใส่ crop=x0,y0,x1,y1@ หน้า path ได้)
import sys
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf', 16) if __import__('os').path.exists('/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf') else None
out, h = sys.argv[1], int(sys.argv[2]); ims = []
for a in sys.argv[3:]:
    lab, p = a.split('=', 1); cr = None
    if '@' in p: c, p = p.split('@', 1); cr = tuple(int(v) for v in c.split(','))
    im = Image.open(p).convert('RGB')
    if cr: im = im.crop(cr)
    im = im.resize((int(im.size[0] * h / im.size[1]), h)); ims.append((lab, im))
W = sum(i.size[0] for _, i in ims) + 6 * (len(ims) - 1)
S = Image.new('RGB', (W, h + 24), 'white'); x = 0; d = ImageDraw.Draw(S)
for lab, im in ims:
    S.paste(im, (x, 24)); d.text((x + 4, 2), lab, fill='red', font=F); x += im.size[0] + 6
S.save(out, quality=88); print(out, S.size)
