# รอบ 6b: ลุกจากล้ม — มุมเอียง/ความสูง/จุดต่ำสุด ทุกเฟรมช่วง fallT 1.6–2.6 วิ + ภาพ POV และมุมข้าง 3 จังหวะ
from t6lib import *
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); return g.state; })"""
MINY = r"""(() => { const g = __game; const V = g.player.position.constructor; g.player.updateMatrixWorld(true); let m = 1e9; const v = new V();
  g.player.traverse(o => { if (!o.isMesh || o.name === 'blob') return; const pa = o.geometry.attributes.position; const st = Math.max(1, Math.floor(pa.count / 3000));
    for (let i = 0; i < pa.count; i += st) { v.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); if (v.y < m) m = v.y; } }); return m; })"""
RUN = r"""(([side, kmh]) => { const g = __game; const mf = eval(window.__MINY); g.camMode = 'pov'; g.v = kmh / 3.6; g.invuln = 99; let t0 = null; const rows = []; let maxStep = 0, prev = null, minY = 9;
  for (let k = 0; k < 60 * 8; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.left = t0 === null && side < 0 ? 1 : 0; g.input.btn.right = t0 === null && side > 0 ? 1 : 0; g.input.btn.accel = t0 !== null && g.state === 'drive' ? 1 : 0;
    window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'fallen' && t0 === null) t0 = k;
    if (t0 !== null) { const tt = (k - t0) / 60; const lz = g.lean.rotation.z * 57.3; const m = mf(); if (tt >= 0.6) minY = Math.min(minY, m); if (prev !== null && tt > 1.0) maxStep = Math.max(maxStep, Math.abs(lz - prev)); prev = lz;
      if (tt >= 1.5 && tt <= 2.8 && k % 3 === 0) rows.push([+tt.toFixed(2), g.state, +lz.toFixed(1), +g.lean.position.y.toFixed(3), +m.toFixed(3), +(g.camera.rotation.z * 57.3).toFixed(1)]); if (tt > 2.8) break; } }
  g.input.btn.left = 0; g.input.btn.right = 0; g.input.btn.accel = 0; return {side, kmh, maxLeanStepDegPerFrame: +maxStep.toFixed(2), minYafter0_6: +minY.toFixed(3), rows}; })"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev(f"window.__MINY = {J(MINY)}")
    for side, kmh in [(-1, 30), (1, 30), (-1, 8), (1, 45)]:
        await t.ev(RESET, [-140, -1.6]); r = await t.ev(RUN, [side, kmh]); print('GETUP', J(r), flush=True)
    # ภาพ POV ช่วงลุก
    await t.ev(RESET, [-140, -1.6])
    await t.ev(r"""(() => { const g = __game; g.camMode = 'pov'; g.v = 30 / 3.6; let t0 = null; for (let k = 0; k < 600; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.left = t0 === null ? 1 : 0; window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'fallen' && t0 === null) t0 = k; if (t0 !== null && g.fallT >= 1.75) break; } g.input.btn.left = 0; return 1; })()""")
    for i in range(4):
        print('SHOT', i, J(await t.ev("[__game.state, +(__game.fallT||0).toFixed(2), +(__game.lean.rotation.z*57.3).toFixed(1), +__game.lean.position.y.toFixed(3)]")), flush=True)
        await t.shot(f'G6b_getup_pov_{i}', 150)
        await t.ev("(()=>{const g=__game; for(let i=0;i<12;i++){ window.__upd(1/60); g.updateCamera(1/60);} return 1;})()")
    await t.close()
run(go)
