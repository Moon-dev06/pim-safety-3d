# tester03 zfight r1 — ระบุชิ้นที่ตีกันในแต่ละภาพ: จับกลุ่มพิกเซลใน mask -> ยิงรังสี -> ผิว 2 ชั้นที่ห่างกัน < 5 ซม.
from ztie import *
import cv2, numpy as np
from PIL import Image
O = '/home/claude/pim-3d/qa/reports/img/tester03_zfight_r1/' + os.environ.get('ZDIR','sweep')
LOG = os.environ.get('ZLOG', '/home/claude/pim-3d/qa/reports/tester03_scripts/zf/sweep.jsonl')
OUT = os.environ.get('ZOUT', '/home/claude/pim-3d/qa/reports/tester03_scripts/zf/pick.jsonl')
only = sys.argv[1] if len(sys.argv) > 1 else ''
recs = [json.loads(l) for l in open(LOG)]
done = set()
if os.path.exists(OUT):
    done = {json.loads(l)['name'] for l in open(OUT)}
def comps(name):
    m = np.array(Image.open(f'{O}/{name}_mask.png').convert('L')) > 0
    H, W = m.shape
    md = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(md, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        real = (lab == i) & m; cnt = int(real.sum())
        if cnt < 25: continue
        ys, xs = np.nonzero(real)
        sel = np.linspace(0, len(xs) - 1, min(3, len(xs))).astype(int)
        out.append({'bbox': [int(x), int(y), int(w), int(h)], 'px': cnt, 'pts': [[float(xs[k] + 0.5) / W, float(ys[k] + 0.5) / H] for k in sel]})
    out.sort(key=lambda c: -c['px'])
    return out[:25]
async def go(p):
    t = await opengame(p)
    for r in recs:
        if r['name'] in done or r['cnt'] == 0: continue
        if only and not r['name'].startswith(only): continue
        cs = comps(r['name'])
        pts = [pt for c in cs for pt in c['pts']]
        try:
            pk = await t.ev("([v,p])=>window.__pick(v,p)", [r['view'], pts])
        except Exception as e:
            print('ERR', r['name'], e, flush=True); continue
        k = 0
        for c in cs:
            c['picks'] = pk[k:k + len(c['pts'])]; k += len(c['pts'])
        open(OUT, 'a').write(json.dumps({'name': r['name'], 'cnt': r['cnt'], 'comps': cs}) + '\n')
        print(r['name'], len(cs), flush=True)
    await t.close()
run(go)
