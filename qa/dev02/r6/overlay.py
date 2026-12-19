import json, sys
sys.path.insert(0, '/home/claude/pim-3d/qa/dev02/r6'); import xform
from PIL import Image, ImageDraw
src, out, cx, cy, S = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6])
im = Image.open(src).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im)
def px(x, y): return ((x - cx) / S + 0.5) * W, ((cy - y) / S + 0.5) * H
D = json.load(open('/home/claude/pim-3d/qa/dev02/r6/osm.json'))
for w in D['ways']:
    t = w['tags']; h = t.get('highway'); col = None
    if h == 'primary': col = (255, 0, 0)
    elif h == 'primary_link': col = (255, 0, 255)
    elif h in ('residential', 'service', 'tertiary', 'unclassified'): col = (0, 160, 255)
    elif t.get('railway') == 'monorail': col = (0, 200, 0)
    if col: d.line([px(*xform.game(*p)) for p in w['pts']], fill=col, width=2)
d.text((8, 8), 'v11 top (deck hidden). red=OSM primary centreline, magenta=primary_link, blue=side roads, green=Pink Line', fill=(0, 0, 0))
im.save(out, quality=90)
