# contact sheet: python3 cs.py out cols scale files...
import sys
from PIL import Image, ImageDraw
out, cols, sc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]
W, H = int(ims[0].size[0]*sc), int(ims[0].size[1]*sc)
rows = (len(ims)+cols-1)//cols
S = Image.new('RGB', (W*cols, (H+14)*rows), 'white'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i%cols)*W, (i//cols)*(H+14)
    S.paste(im.resize((W, H)), (x, y+14)); d.text((x+2, y+1), '/'.join(f.split('/')[-2:])[-28:], fill='red')
S.save(out, quality=85)
