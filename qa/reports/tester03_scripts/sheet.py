# contact sheet: python3 sheet.py out.jpg cols tilew file1 file2 ...
import sys
from PIL import Image, ImageDraw
out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]
th = max(int(im.size[1] * tw / im.size[0]) for im in ims)
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * tw, rows * (th + 16)), 'white'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    im = im.resize((tw, int(im.size[1] * tw / im.size[0])))
    x, y = (i % cols) * tw, (i // cols) * (th + 16)
    S.paste(im, (x, y + 16)); d.text((x + 3, y + 2), '/'.join(f.split('/')[-2:]), fill='red')
S.save(out, quality=85)
