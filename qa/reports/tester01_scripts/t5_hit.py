# รอบ 5: จังหวะชน A/B/C (จุดหยุด X1.0 Y-5 ที่เกมวางหลังเลยเส้น และ X1.5 Y-6.5) — ระยะ vertex ณ เฟรมที่เกมนับว่าชน + ต่ำสุดทั้งคลิป
#   + จุดที่ใกล้กันที่สุด แล้วถ่ายภาพมุมบน 4.5 ม. เหนือจุดนั้น และมุมพื้น 0.6 ม. มองตั้งฉาก (ถ้าแตะจริงต้องไม่เห็นช่องว่าง)
import sys
from t5lib import *
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
CLOSE = r"""(() => { const g = __game, an = window.__an; const P = g.player, O = an.hit.other.obj; const V = P.position.constructor;
  // จุดคู่ที่ใกล้สุด (vertex-vertex) ระหว่างสองคัน (สุ่มตัวอย่าง) บนระนาบ + ความสูงซ้อนกัน
  const a = window.__verts(P, 4000), b = window.__verts(O, 4000); let best = 1e9, pa = null, pb = null;
  for (let i = 0; i < a.length; i += 2) { const p = a[i]; for (let j = 0; j < b.length; j += 2) { const q = b[j]; if (Math.abs(p.y - q.y) > 0.25) continue; const d = (p.x - q.x) ** 2 + (p.z - q.z) ** 2; if (d < best) { best = d; pa = p; pb = q; } } }
  return {vgap: +window.__vgap(P, O).toFixed(3), vv: +Math.sqrt(best).toFixed(3), mid: pa ? [+((pa.x + pb.x) / 2).toFixed(2), +((-pa.z - pb.z) / 2).toFixed(2), +((pa.y + pb.y) / 2).toFixed(2)] : null, dir: pa ? [+(pb.x - pa.x).toFixed(3), +(-(pb.z - pa.z)).toFixed(3)] : null, t: +an.t.toFixed(2)}; })()"""
CAM = r"""(([x, y, z, tx, ty, tz]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(x, z, -y); g.camera.lookAt(tx, tz, -ty); g.camera.updateMatrixWorld(true); document.getElementById('hud').style.visibility = 'hidden'; return 1; })"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    for (X, Y) in [(1.0, -5.0), (1.5, -6.5)]:
        for kind in ['A', 'B', 'C']:
            await t.ev(SETUP2, [kind, X, Y])
            r = await t.ev(r"""(() => { const an = window.__an; let k = 0; while (!an.done && an.hitT === null && k++ < 1500) an.update(1/60); return an.hitT; })()""")
            c = await t.ev(CLOSE)
            mn = await t.ev(r"""(() => { const g = __game, an = window.__an; let m = 1e9, tm = null, k = 0; while (!an.done && k++ < 300) { an.update(1/60); if (k % 2) continue; const d = window.__vgap(g.player, an.hit.other.obj); if (d < m) { m = d; tm = an.t; } } return [+m.toFixed(3), +tm.toFixed(2)]; })()""")
            print('HIT', X, Y, kind, J({'hitT': r, **c, 'minAfterHit': mn}), flush=True)
            if X == 1.0 and c['mid']:
                await t.ev(SETUP2, [kind, X, Y]); await t.ev(r"""(() => { const an = window.__an; let k = 0; while (!an.done && an.hitT === null && k++ < 1500) an.update(1/60); return 1; })()""")
                mx, my, mz = c['mid']; dx, dy = c['dir']; L = max(1e-3, (dx * dx + dy * dy) ** 0.5); nx, ny = -dy / L, dx / L
                await t.ev(CAM, [mx + 0.01, my - 0.3, 4.5, mx, my, 0]); await t.shot(f'HIT_{kind}_top45', 300)
                await t.ev(CAM, [mx + nx * 2.2, my + ny * 2.2, 0.6, mx, my, max(0.3, mz)]); await t.shot(f'HIT_{kind}_side', 300)
                await t.ev(CAM, [mx - nx * 2.2, my - ny * 2.2, 0.6, mx, my, max(0.3, mz)]); await t.shot(f'HIT_{kind}_side2', 300)
                await t.ev("document.getElementById('hud').style.visibility = ''")
    # เสาป้ายทางม้าลาย (Y 1.2 ซ้ายสุด) มุม POV เลนซ้ายสุดก่อน/ที่/เลยเส้น + มุมข้างตอนผ่านเสา
    for (X, Y) in [(-5.5, -8.0), (-5.5, -1.0), (-5.5, 1.2)]:
        await t.ev(f"(()=>{{const g=__game; g.resetLevel(); g.pos.X={X}; g.pos.Y={Y}; g.heading=0; g.v=0; g.syncPlayer(); g.startDrive(); g.camMode='pov'; g.setRiderVisible(false); g.updateCamera(1/60); document.getElementById('hud').style.visibility=''; return 1;}})()")
        o = await t.ev(OBST if False else "1")
        await t.shot(f'POLE_pov_X{X}_Y{Y}', 300)
    await t.ev("(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); g.camera.position.set(-3.0, 1.6, -(1.2+5)); g.camera.lookAt(-6.5, 1.0, -1.2); return 1;})()")
    await t.shot('POLE_side_at_pass', 300)
    await t.close()
run(go)
