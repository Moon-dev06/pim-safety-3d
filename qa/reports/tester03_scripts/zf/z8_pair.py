# tester03 zfight r1 — คู่ภาพก่อน/หลังขยับกล้องเล็กน้อย + diff + กรอบแดง
# ใช้: python3 z8_pair.py jobs.json   (list ของ {id, view, shift:{dx,dy,dz,rot}, box:[x0,y0,x1,y1], zoom})
from ztie import *
import numpy as np
from PIL import Image, ImageDraw, ImageChops
OUT = '/home/claude/pim-3d/qa/reports/img/tester03_zfight_r1/ev'
jobs = json.load(open(sys.argv[1]))
def load(url):
    return Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGB')
async def go(p):
    t = await opengame(p)
    for j in jobs:
        v0 = dict(j['view']); v1 = dict(j['view'])
        sh = j.get('shift', {'dx': 0.03})
        if v1['mode'] == 'pov':
            v1.update(sh)
        else:
            if 'rot' in sh: v1['rot'] = sh['rot']
            v1['p'] = [v1['p'][0] + sh.get('dx', 0), v1['p'][1] + sh.get('dy', 0), v1['p'][2] + sh.get('dz', 0)]
            v1['l'] = [v1['l'][0] + sh.get('dx', 0), v1['l'][1] + sh.get('dy', 0), v1['l'][2] + sh.get('dz', 0)]
        a = load(await t.ev("(v)=>window.__plain(v)", v0)); b = load(await t.ev("(v)=>window.__plain(v)", v1))
        r = await t.ev("([v,w])=>window.__tieView(v,w)", [v0, False])
        os.makedirs(OUT, exist_ok=True)
        a.save(f"{OUT}/{j['id']}_A.png"); b.save(f"{OUT}/{j['id']}_B.png")
        x0, y0, x1, y1 = j['box']; z = j.get('zoom', 3)
        ca, cb = a.crop((x0, y0, x1, y1)), b.crop((x0, y0, x1, y1))
        d = np.abs(np.asarray(ca, int) - np.asarray(cb, int)).max(2)
        dm = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8)).convert('RGB')
        mk = None
        if r['mask']:
            mk = load(r['mask']).crop((x0, y0, x1, y1))
        W, H = (x1 - x0) * z, (y1 - y0) * z
        # แถวบน: ภาพเต็มย่อพร้อมกรอบแดง ; แถวล่าง: ก่อน | หลัง | ต่างกัน | ความลึกเท่ากัน(tie)
        full = a.copy(); dr = ImageDraw.Draw(full)
        for k in range(4): dr.rectangle((x0 - k, y0 - k, x1 + k, y1 + k), outline=(255, 0, 0))
        fw = W * 2; fh = int(full.size[1] * fw / full.size[0]); full = full.resize((fw, fh))
        panels = [ca, cb, dm] + ([mk] if mk else [])
        S = Image.new('RGB', (max(fw, W * 2), fh + (H + 22) * 2 + 22), 'white'); g = ImageDraw.Draw(S)
        S.paste(full, (0, 22)); g.text((4, 4), f"{j['id']}  {j.get('title','')}", fill=(200, 0, 0))
        labs = ['BEFORE (camera A)', f"AFTER camera moved {sh} (m / rad)", 'DIFF |before-after| x4', 'DEPTH TIE mask (LEQUAL vs LESS) = z-fight pixels']
        for i, pnl in enumerate(panels):
            px, py = (i % 2) * W, fh + 22 + (i // 2) * (H + 22)
            S.paste(pnl.resize((W, H), Image.NEAREST), (px, py + 18)); g.text((px + 4, py + 3), labs[i], fill=(0, 0, 0))
            ImageDraw.Draw(S).rectangle((px, py + 18, px + W - 1, py + 18 + H - 1), outline=(255, 0, 0), width=3)
        S.save(f"{OUT}/{j['id']}.jpg", quality=88)
        print(j['id'], 'tie px in box', int((np.asarray(mk).max(2) > 0).sum()) if mk else 0, 'diff px>24', int((d > 24).sum()), flush=True)
    await t.close()
run(go)
