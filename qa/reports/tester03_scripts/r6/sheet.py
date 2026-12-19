# contact sheet: sheet.py out.jpg cols tileW img1 img2 ... (ชื่อไฟล์ใต้ภาพ)
import sys
from PIL import Image, ImageDraw
out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]
th = int(tw * ims[0].size[1] / ims[0].size[0])
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * tw, rows * (th + 16)), (30, 30, 30)); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * tw, (i // cols) * (th + 16)
    S.paste(im.resize((tw, int(tw * im.size[1] / im.size[0]))), (x, y)); d.text((x + 3, y + th + 2), '/'.join(f.split('/')[-2:]), fill=(255, 255, 0))
S.save(out, quality=88)
