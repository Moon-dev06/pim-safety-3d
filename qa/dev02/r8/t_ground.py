import json, math, hashlib, time, sys
import numpy as np
from PIL import Image
OSMD = json.load(open('/mnt/user-data/outputs/pim3d_render/osm_v11.json'))
GROUND_LANDUSE = eval(open('landuse_lit.txt').read())
exec(open('v11d_ground.py').read())
t = time.time(); a = _ground_tex(); print('t', time.time() - t)
im = Image.fromarray(a[::-1]); im.save('/tmp/z8/ground.png')
im.resize((1024, 1024)).save('/tmp/z8/ground_s.png')
# crop near-road region around Y -40..140 left & right
W = 2048; r0 = int((140 + 460) / 900 * W); r1 = int((-40 + 460) / 900 * W)
im.crop((600, W - r0, 1500, W - r1)).save('/tmp/z8/ground_c.png')
