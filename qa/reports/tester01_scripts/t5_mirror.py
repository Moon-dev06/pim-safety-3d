# รอบ 5: ท้องฟ้าตามกล้องในเฟรมเดียว (World.js) -> กระจกมองหลังยังเห็นฟ้าปกติไหม
#   อ่านพิกเซลจาก mirrorRT ตรงๆ (แถวบน 30% = ส่วนฟ้า) + ภาพ POV ซูมกระจก ; หลายตำแหน่ง + หลังกล้องกระโดด (เฟรมแรก)
import sys
from t5lib import *
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.v = 0; g.syncPlayer(); g.startDrive(); g.camMode='pov'; g.setRiderVisible(false); g.updateCamera(1/60); return g.state; })"""
READ = r"""(() => { const g = __game, r = g.renderer, rt = g.mirrorRT; const W = rt.width, H = rt.height; const buf = new Uint8Array(W * H * 4);
  r.readRenderTargetPixels(rt, 0, 0, W, H, buf);
  // แถวของ render target: y=0 คือล่างสุด -> แถวบนของภาพ = y สูง
  const stat = (y0, y1) => { let n = 0, s = [0,0,0], dark = 0, blue = 0; for (let y = y0; y < y1; y++) for (let x = 0; x < W; x += 2) { const i = (y * W + x) * 4; const R = buf[i], G = buf[i+1], B = buf[i+2]; s[0] += R; s[1] += G; s[2] += B; n++; if (R + G + B < 45) dark++; if (B > R + 8 && B > 120) blue++; } return {mean: s.map(v => Math.round(v / n)), dark: +(dark / n).toFixed(3), skyish: +(blue / n).toFixed(3)}; };
  return {top30: stat(Math.floor(H * 0.7), H), mid: stat(Math.floor(H * 0.4), Math.floor(H * 0.7)), bottom: stat(0, Math.floor(H * 0.4)), domeScale: (() => { let s = null; g.scene.traverse(o => { if (o.isMesh && o.geometry && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius === 850) s = [+o.scale.x.toFixed(3), +o.position.x.toFixed(1), +o.position.z.toFixed(1)]; }); return s; })(), cam: [+g.camera.position.x.toFixed(1), +g.camera.position.z.toFixed(1)]}; })()"""
RENDER2 = "(()=>{ for (let i = 0; i < 2; i++) window.__r0(); return __game.mirrorFrame; })()"
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    for tag, y, x in [('start', -172, -1.6), ('m120', -120, -1.6), ('m60', -60, 2.6), ('stopUnderDeck', -6.5, 1.5), ('passLine', 8, -1.6)]:
        await t.ev(RESET, [y, x]); await t.ev(RENDER2)
        print('MIRROR', tag, J(await t.ev(READ)), flush=True)
        await t.shot(f'M_{tag}', 300)
    # กล้องกระโดด: อยู่ที่ -172 แล้ววาร์ปไป -6.5 ใต้สะพาน เรนเดอร์ "เฟรมเดียว" แล้วอ่านกระจก (กระจกเรนเดอร์ทุก 2 เฟรม -> บังคับให้เฟรมนี้เป็นเฟรมกระจก)
    await t.ev(RESET, [-172, -1.6]); await t.ev(RENDER2)
    r = await t.ev("""(()=>{ const g=__game; g.pos.Y=-6.5; g.pos.X=1.5; g.syncPlayer(); g.updateCamera(1/60); g.mirrorFrame = 0; window.__r0(); return g.mirrorFrame; })()""")
    print('MIRROR jump1frame', J(await t.ev(READ)), flush=True)
    # กลับด้าน: หันหลัง 180 องศาทันที
    r = await t.ev("""(()=>{ const g=__game; g.heading=Math.PI*0.5; g.syncPlayer(); g.updateCamera(1/60); g.mirrorFrame = 0; window.__r0(); return 1; })()""")
    print('MIRROR yaw90 1frame', J(await t.ev(READ)), flush=True)
    await t.shot('M_yaw90', 300)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
