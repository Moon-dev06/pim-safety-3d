# รอบ 5: กดเอียงขวาแล้วกดซ้ายแก้ทันที — รถกลับมาตั้งตรงได้ไหม หรือล้ม (พบจากปุ่มบนจอมือถือ: ขวา 0.5 วิ -> ซ้าย 0.5 วิ ที่ 36 กม./ชม. แล้วล้ม)
from t5lib import *
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    r = await t.ev(r"""(()=>{ const g = __game; const out = [];
      const run = (kmh, hold, mode) => { g.resetLevel(); g.pos.Y = -160; g.pos.X = -1.6; g.heading = 0; g.syncPlayer(); g.startDrive(); g.input.enabled = true; g.input.mode = 'keys'; g.v = kmh / 3.6; g.phi = 0;
        const tr = []; let fellAt = null, k = 0, phase = 'R', tUp = null, maxPhi = 0;
        for (; k < 60 * 4; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.accel = 1;
          const t = k / 60; if (t < hold) { g.input.btn.right = 1; g.input.btn.left = 0; } else if (mode === 'leftHold' ? (g.phi > 0.03) : (t < hold * 2)) { g.input.btn.right = 0; g.input.btn.left = 1; phase = 'L'; } else { g.input.btn.right = 0; g.input.btn.left = 0; phase = 'free'; }
          window.__upd(1/60); maxPhi = Math.max(maxPhi, g.phi * 57.3); if (k % 6 === 0) tr.push([+t.toFixed(2), phase, +(g.phi*57.3).toFixed(1), +(g.v*3.6).toFixed(0)]);
          if (tUp === null && t > hold && Math.abs(g.phi) < 0.03) tUp = +(t - hold).toFixed(2);
          if (g.state === 'fallen') { fellAt = +t.toFixed(2); break; } }
        g.input.btn.left = 0; g.input.btn.right = 0; g.input.btn.accel = 0;
        return {kmh, hold, mode, fellAt, uprightAfter: tUp, maxPhiDeg: +maxPhi.toFixed(1), trace: tr.slice(0, 30)}; };
      for (const kmh of [15, 25, 36, 50]) for (const hold of [0.25, 0.5]) for (const mode of ['leftSame', 'leftHold']) out.push(run(kmh, hold, mode));
      return {fallLeanDeg: null, out}; })()""")
    for o in r['out']: print('CTL', J({k: v for k, v in o.items() if k != 'trace'}), flush=True)
    for o in r['out']:
        if o['kmh'] == 36 and o['hold'] == 0.5: print('TRACE', o['mode'], J(o['trace']), flush=True)
    await t.close()
run(go)
