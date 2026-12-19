# รอบ 6: ตรวจซ้ำกรณีคลาน (creep) แล้วรถเก๋ง A ซ้อนรถเรา (t6_creep P-1.5_-9 minGapA -0.915) — ติดตามทีละเฟรม + ภาพ ณ ระยะใกล้สุด
import sys
from t6lib import *
import t5_nat as N
TRK = r"""(([n]) => { const g = __game; const A = g.actors.carLeft, P = g.player; const rows = []; let best = 9, bestK = -1;
  for (let k = 0; k < n; k++) { g.input.btn.brake = g.state === 'drive' ? 1 : 0; g.input.btn.accel = 0; window.__upd(1/60);
    const d = window.__vgap(P, A); if (d < best) { best = d; bestK = k; }
    if (k % 6 === 0) rows.push([k, g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.heading*57.3).toFixed(0), +A.position.x.toFixed(2), +(-A.position.z).toFixed(2), +d.toFixed(2)]);
    if (g.state === 'question' || g.state === 'repos') break; }
  return {best: +best.toFixed(3), bestK, rows}; })"""
STEPN = r"""((n) => { const g = __game; for (let k = 0; k < n; k++) { g.input.btn.brake = g.state === 'drive' ? 1 : 0; window.__upd(1/60); } return [g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +__game.actors.carLeft.position.x.toFixed(2), +(-__game.actors.carLeft.position.z).toFixed(2), +window.__vgap(g.player, g.actors.carLeft).toFixed(3)]; })"""
TOP = r"""(() => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 0.01, 9, p.z - 1.0); g.camera.lookAt(p.x, 0, p.z - 1.0); g.camera.updateMatrixWorld(true); return 1; })()"""
GND = r"""(() => { const g = __game; const p = g.player.position; g.camera.position.set(p.x + 3.5, 0.9, p.z + 2.5); g.camera.lookAt(p.x - 0.5, 0.5, p.z - 1.0); g.camera.updateMatrixWorld(true); return 1; })()"""
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    cases = [(-1.5, -9, 40), (0, -14, 40), (-1.5, -9, 41), (-1.5, -12, 40), (-1.5, -10, 40)]
    for (X, Y, seed) in cases:
        await t.ev(N.SEED, seed); await t.ev(N.RESET, [Y, X]); await t.ev("(()=>{const g=__game; g.v=1.0; return 1;})()")
        A0 = await t.ev("[+__game.actors.carLeft.position.x.toFixed(2), +(-__game.actors.carLeft.position.z).toFixed(2), __game.actors.carLeft.visible]")
        r = await t.ev(TRK, [60 * 20]); print('TRK', X, Y, seed, 'A0', A0, J(r), flush=True)
        if r['best'] < 0.05 and (X, Y, seed) == (-1.5, -9, 40):
            await t.ev(N.SEED, seed); await t.ev(N.RESET, [Y, X]); await t.ev("(()=>{const g=__game; g.v=1.0; return 1;})()")
            k = r['bestK']
            for i, kk in enumerate([max(0, k - 40), k]):
                s = await t.ev(STEPN, kk - (0 if i == 0 else max(0, k - 40)) + 1); print('AT', kk, J(s), flush=True)
                await t.ev(TOP); await t.shot(f'CA_{i}_top', 300); await t.ev(GND); await t.shot(f'CA_{i}_gnd', 300)
                await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); return 1;})()"); await t.shot(f'CA_{i}_pov', 300)
    await t.close()
run(go)
