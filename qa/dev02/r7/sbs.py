# ภาพเทียบ ซ้าย = v11, ขวา = v11c
import sys
from PIL import Image, ImageDraw, ImageFont
da, db, out = sys.argv[1], sys.argv[2], sys.argv[3]; cams = sys.argv[4].split(','); la = sys.argv[5] if len(sys.argv) > 5 else 'v11'; lb = sys.argv[6] if len(sys.argv) > 6 else 'v11c'
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: F = None
rows = []
for c in cams:
    a = Image.open(f'{da}/{c}.png').convert('RGB'); b = Image.open(f'{db}/{c}.png').convert('RGB')
    w, h = a.size; s = Image.new('RGB', (2 * w + 6, h), 'white'); s.paste(a, (0, 0)); s.paste(b, (w + 6, 0))
    d = ImageDraw.Draw(s)
    for x, t in ((0, f'{la} {c}'), (w + 6, f'{lb} {c}')):
        d.rectangle((x, 0, x + d.textlength(t, font=F) + 10, 20), fill='black'); d.text((x + 5, 2), t, fill='yellow', font=F)
    rows.append(s)
W = max(r.size[0] for r in rows); H = sum(r.size[1] + 4 for r in rows)
S = Image.new('RGB', (W, H), 'white'); y = 0
for r in rows: S.paste(r, (0, y)); y += r.size[1] + 4
S.save(out, quality=88); print(out, S.size)
