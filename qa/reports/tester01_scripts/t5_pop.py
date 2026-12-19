# รอบ 5: รถโผล่ (R-21) — ขี่จากจุดเริ่มจริง -172 เลนกลาง ~30 กม./ชม. บันทึกทุกเฟรม: รถคันไหนเริ่มมองเห็น (visible + อยู่ในกรอบกล้อง) ที่ระยะเท่าไร
#   + ภาพ POV ทุก 2 ม. ช่วง Y -110..-80 และภาพก่อน/หลังเฟรมที่รถโผล่ใกล้สุด
from t5lib import *
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.state='topic'; return g.state; })"""
TRACK = r"""(([untilY, chunk]) => { const g = __game; const cam = g.camera; const S = window.__P || (window.__P = {seen: new Map(), ev: [], k: 0});
  const inView = (o) => { cam.updateMatrixWorld(true); const M = new cam.matrixWorld.constructor().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const p = o.position.clone(); p.y += 0.8; p.applyMatrix4(M); return Math.abs(p.x) < 1 && Math.abs(p.y) < 1 && p.z < 1 && p.z > -1; };
  for (let c = 0; c < chunk; c++, S.k++) { if (g.state === 'drive') { g.input.btn.accel = g.v * 3.6 < 30 ? 1 : 0; g.pos.X += Math.max(-0.03, Math.min(0.03, -1.6 - g.pos.X)); g.phi *= 0.9; g.invuln = 99; }
    window.__upd(1/60); g.updateCamera(1/60);
    for (const n of g.npcs) { const o = n.obj; if (!o || !o.visible || !o.parent) continue; if (!S.seen.has(o)) { const iv = inView(o); S.seen.set(o, iv); if (iv) S.ev.push({k: S.k, t: +(S.k/60).toFixed(2), who: n.actor || ('npc' + (n.dir > 0 ? '+' : '-')), dist: +(n.Y - g.pos.Y).toFixed(1), X: +n.X.toFixed(1), Y: +n.Y.toFixed(1), pY: +g.pos.Y.toFixed(1), state: g.state}); }
      else if (S.seen.get(o) === false && inView(o)) { S.seen.set(o, true); S.ev.push({k: S.k, t: +(S.k/60).toFixed(2), who: (n.actor || ('npc' + (n.dir > 0 ? '+' : '-'))) + '(เข้ากรอบ)', dist: +(n.Y - g.pos.Y).toFixed(1), X: +n.X.toFixed(1), pY: +g.pos.Y.toFixed(1), state: g.state}); } }
    if (g.pos.Y >= untilY || g.state !== 'drive' && g.state !== 'topic') break; }
  return {k: S.k, Y: +g.pos.Y.toFixed(2), v: +(g.v*3.6).toFixed(1), state: g.state}; })"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.ev(FREEZE)
    # topic จริงยังอยู่ (setTimeout 2.6 วิ) -> รอให้เข้า drive เองแบบเกมจริง
    await t.pg.wait_for_function("__game.state==='drive'", timeout=60000)
    await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); return 1;})()")
    print('START', J(await t.ev("[__game.pos.X, __game.pos.Y, __game.actorsOut, __game.npcs.length]")), flush=True)
    await t.ev(TRACK, [-170, 1]); await t.shot('P_first_frame', 300)
    ys = list(range(-110, -79, 2))
    for y in ys:
        r = await t.ev(TRACK, [y, 6000])
        await t.shot(f'P_pov_Y{y}', 250)
    r = await t.ev(TRACK, [-15, 6000])
    print('END', J(r), flush=True)
    ev = await t.ev("window.__P.ev")
    print('POPEV', J(ev), flush=True)
    near = [e for e in ev if e['dist'] > 0 and e['dist'] < 100 and '(เข้ากรอบ)' not in e['who']]
    print('NEAR (<100 m first seen in view)', J(near), flush=True)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
