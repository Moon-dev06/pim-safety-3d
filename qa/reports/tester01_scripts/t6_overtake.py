# รอบ 6: เล่นธรรมชาติจากจุดเริ่ม -172: แซงรถเก๋ง A ทางเลนขวา แล้วกลับเข้าเลนกลาง (เลนของ A) หยุดก่อนเส้น -> รถ A ที่วิ่งตามมาจอดทับรถเราไหม
import sys
from t6lib import *
import t5_nat as N
TOP = r"""(() => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 0.01, 10, p.z - 1.0); g.camera.lookAt(p.x, 0, p.z - 1.0); g.camera.updateMatrixWorld(true); return 1; })()"""
BACK = r"""(() => { const g = __game; const p = g.player.position; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(p.x + 4.0, 1.6, p.z + 6.0); g.camera.lookAt(p.x - 0.5, 0.6, p.z); g.camera.updateMatrixWorld(true); return 1; })()"""
MON = r"""(([n]) => { const g = __game; const A = g.actors.carLeft, P = g.player; const M = window.__OM || (window.__OM = {best: 9, at: null, rows: []});
  for (let k = 0; k < n; k++) { const s = g.state; if (s === 'drive') { g.invuln = 0; } window.__upd(1/60); const st = g.state;
    if (A.visible && Math.abs(A.position.z + g.pos.Y) < 8) { const d = window.__vgap(P, A); if (d < M.best) { M.best = +d.toFixed(3); M.at = [st, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +A.position.x.toFixed(2), +(-A.position.z).toFixed(2)]; } }
    if (st === 'question' || st === 'choose' || st === 'repos') break; }
  return {state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), best: M.best, at: M.at}; })"""
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    # (laneStart, laneEnd, swY, accelTo, brakeAt, seed)
    cases = [(2.5, -1.5, -45, -25, -16, 51), (2.5, -1.5, -40, -22, -14, 52), (2.5, -1.5, -35, -20, -12, 53), (2.5, 2.5, 99, -25, -16, 54)]
    for i, (la, lb, swY, au, ba, seed) in enumerate(cases):
        await t.ev(N.SEED, seed); await t.ev(N.RESET, [-172, la]); await t.ev("window.__OM = null"); await t.ev("__game.setRiderVisible(false)")
        shot = False
        while True:
            r = await t.ev(N.DRIVE, [au, ba, la, lb, swY, 0.06, 30])
            m = await t.ev("window.__OM ? window.__OM.best : 9")
            A = await t.ev("[__game.actors.carLeft.visible, +__game.actors.carLeft.position.x.toFixed(2), +(-__game.actors.carLeft.position.z).toFixed(2), __game.state, +__game.pos.X.toFixed(2), +__game.pos.Y.toFixed(2), +window.__vgap(__game.player, __game.actors.carLeft).toFixed(3)]")
            if A[6] < 0.0 and not shot:
                print('OVERLAP', i, J(A), flush=True)
                await t.ev(TOP); await t.shot(f'OT_{i}_top', 200); await t.ev(BACK); await t.shot(f'OT_{i}_back', 200)
                await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); return 1;})()"); shot = True
            if r['k'] % 300 < 30: print('  ', i, r['k'], r['state'], A, flush=True)
            if r['repos']:
                await t.pg.wait_for_function("__game.state!=='repos'", timeout=20000); await t.ev("window.__S.done = true"); break
            if r['done'] or r['k'] >= 60 * 90: break
        S = await t.ev("(()=>{const S=window.__S; return {stopAt:S.stopAt, creep:S.creep&&{X0:S.creep.X0,Y0:S.creep.Y0,minGapA:S.creep.minGapA,atA:S.creep.atA}, backup:S.backup&&{X0:S.backup.X0,Y0:S.backup.Y0,minGapA:S.backup.minGapA,atA:S.backup.atA}, repos:S.repos||null, vmax:S.vmax};})()")
        print('CASE', i, J(S), flush=True)
        try: await t.pg.wait_for_function("__game.state==='choose'", timeout=30000)
        except Exception as e: print('NOCHOOSE', i, await t.ev("__game.state"))
    await t.close()
run(go)
