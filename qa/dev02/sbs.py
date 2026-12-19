# side-by-side: real | render   usage: python3 sbs.py <shotsdir> <tag> shot1,shot2,...
import sys
from PIL import Image, ImageDraw
d, tag, shots = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
R = '/home/claude/pim-3d/qa/ref/streetview_%s.jpg'
rows = []
for s in shots:
    a = Image.open(R % s).convert('RGB')
    a = a.crop((40, 0, 440, 360)).resize((480, 432))  # ตัดขอบหน้าจอมือถือ ใกล้ 16:9 มากขึ้น
    b = Image.open(f'{d}/{s}.png').convert('RGB').resize((768, 432))
    im = Image.new('RGB', (480 + 768 + 6, 432), 'white'); im.paste(a, (0, 0)); im.paste(b, (486, 0))
    ImageDraw.Draw(im).text((492, 6), f'{s} render {tag}', fill=(255, 255, 0))
    ImageDraw.Draw(im).text((6, 410), f'{s} Street View', fill=(255, 255, 0))
    rows.append(im)
out = Image.new('RGB', (rows[0].width, sum(r.height + 6 for r in rows)), 'white')
y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height + 6
out.save(f'/home/claude/pim-3d/qa/dev02/cmp_{tag}.jpg', quality=88)
print(f'/home/claude/pim-3d/qa/dev02/cmp_{tag}.jpg')
