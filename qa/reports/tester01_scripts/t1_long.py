# ขับเต็มระยะจากจุดเริ่มจริง (ไม่ใช้ startY) ด้วยคนขับอัตโนมัติง่ายๆ (ปุ่มซ้าย/ขวา/เร่ง/เบรก) แล้วดูรถ A/B วิ่งมาด้วยกัน
import json
from t1lib2 import *

DRIVE = r"""(([n, brakeAt]) => { const g = __game; const rows = []; let k = 0;
  for (; k < n; k++) {
    const tx = g.rightEdge(g.pos.Y) - 1.8; const e = tx - g.pos.X - g.phi * 2 + g.heading * 3;
    g.input.btn.right = e > 0.25 ? 1 : 0; g.input.btn.left = e < -0.25 ? 1 : 0;
    g.input.btn.accel = g.v < 8 ? 1 : 0; g.input.btn.brake = g.pos.Y > brakeAt ? 1 : 0;
    window.__upd(1/60);
    if (k % 30 === 0) { const a = g.npcs.filter(x => x.actor).map(x => [x.actor, +(x.Y - g.pos.Y).toFixed(1), +x.X.toFixed(1), x.obj.visible]);
      rows.push({t: +(k/60).toFixed(1), Y: +g.pos.Y.toFixed(1), X: +g.pos.X.toFixed(2), v: +(g.v*3.6).toFixed(1), st: g.state, score: +g.score.toFixed(0), actors: a, opp: g.actors.carOpposite.visible, warn: document.getElementById('warning').hidden ? '' : document.getElementById('warning').innerText, nav: document.getElementById('nav').hidden ? '' : document.getElementById('nav').innerText}); }
    if (g.state === 'question' || g.state === 'creep') break;
  }
  g.input.btn = {accel: 0, brake: 0, left: 0, right: 0}; g.updateCamera(1/60);
  return {k, state: g.state, rows}; })"""

async def go(p):
    t = await T(p, '').open()
    await t.start()
    await t.ev(FREEZE)
    print('start pos', await t.ev("JSON.stringify(__game.pos)"), flush=True)
    await t.shot('L0_start', 600)
    allrows = []
    for i, (n, name) in enumerate([(60 * 9, 'L1_y-100'), (60 * 6, 'L2_actors'), (60 * 15, None)]):
        r = await t.ev(DRIVE, [n, -12])
        allrows += r['rows']
        for rw in r['rows']: print(json.dumps(rw, ensure_ascii=False), flush=True)
        if name: await t.shot(name, 600)
        if r['state'] != 'drive': break
    before = await t.ev("Object.fromEntries(Object.entries(__game.actors).map(([k,a])=>[k,[+a.position.x.toFixed(2), +a.position.z.toFixed(2), a.visible]]))")
    await t.ev(STEP, [60 * 5, None, ['question']])
    after = await t.ev("Object.fromEntries(Object.entries(__game.actors).map(([k,a])=>[k,[+a.position.x.toFixed(2), +a.position.z.toFixed(2), a.visible]]))")
    print('actors before question', before, '\nactors at question', after, '\nstopPos', await t.ev("JSON.stringify(__game.stopPos)"), 'levelTime', await t.ev("__game.levelTime.toFixed(1)"), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    await t.shot('L3_choose', 500)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()

run(go)
