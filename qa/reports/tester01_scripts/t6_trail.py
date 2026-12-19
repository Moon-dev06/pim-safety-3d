# รอบ 6: แผนผังรอยทางของทุกคันในคลิป A/B/C/safe (จุดหยุด X1.0/Y-5 และ X2.0/Y-8) ทับบนแผนที่ความสูงจริงของฉาก v10
#   จุดสีบนแผนผัง = vertex ของรถที่ต่ำกว่า 0.45 ม. (ล้อ/ตัวถังล่าง) ทุก 6 เฟรม ; สีพื้น: เทาเข้ม=ถนน, เขียว=เกาะ/ทางเท้า ≤0.3, เหลือง=คันหิน 0.3–0.45, ส้ม, ฟ้า=สูง ≤3 (ป้อม/พุ่ม), ม่วง=เสา
from t6lib import *
from PIL import Image, ImageDraw
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
TR = r"""(() => { const g = __game, an = window.__an; const P = g.player; const nm = o => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const ms = an.movers.map(m => m.obj); const out = {}; let k = 0; const M = window.__HM; let over = {};
  while (!an.done && k++ < 1500) { an.update(1/60); if (k % 6) continue; for (const o of ms) { const n = nm(o); const a = out[n] || (out[n] = []);
      for (const v of window.__verts(o, 1500)) { if (v.y > 0.45) continue; a.push([+v.x.toFixed(2), +(-v.z).toFixed(2)]); const h = window.__hAt(v.x, -v.z); if (h !== null && h > 0.06 && v.y < h - 0.02) { over[n] = (over[n] || 0) + 1; } } } }
  for (const n in out) { const seen = new Set(); out[n] = out[n].filter(p => { const kk = Math.round(p[0] * 10) + ',' + Math.round(p[1] * 10); if (seen.has(kk)) return false; seen.add(kk); return true; }); }
  return {out, over}; })()"""
COL = {'player': (255, 220, 0), 'carLeft': (255, 255, 255), 'motoLeft': (40, 160, 255), 'carOpposite': (255, 60, 60)}
async def go(p):
    t = await T(p, '').open()
    await t.ev(VGEOM); print('HMAP', J(await t.ev(HMAP)), flush=True)
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    x0, x1, y0, y1 = -8, 20, -12, 50; S = 10  # 10 px / m
    base = await t.ev(HMIMG, [x0, x1, y0, y1]); bp = save_hm_png(base, '/tmp/t01_hm_base.png')
    for (X, Y) in [(1.0, -5), (2.0, -8)]:
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, X, Y]); r = await t.ev(TR)
            print('OVER', X, Y, kind, J(r['over']), J({n: len(v) for n, v in r['out'].items()}), flush=True)
            im = Image.open(bp).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST); d = ImageDraw.Draw(im)
            for n, pts in r['out'].items():
                c = COL.get(n, (255, 0, 255))
                for (px, py) in pts:
                    if x0 <= px <= x1 and y0 <= py <= y1: d.point(((px - x0) * S, (y1 - py) * S), fill=c)
            d.text((5, 5), f'{kind} stop X{X} Y{Y}  yellow=player white=carLeft(A) blue=motoLeft(B) red=carOpposite(C)', fill=(255, 255, 255))
            im.save(f'{t01lib.IMG}/TR_X{X}_Y{Y}_{kind}.png')
    await t.close()
run(go)
