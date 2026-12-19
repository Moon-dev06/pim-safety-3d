# รอบ 6b: ผู้เล่นจอดเลนกลางก่อนรถ A มาถึง — รถ A ต้องไม่ทะลุ, คำถาม/หน้าเลือก/คลิป A B C safe ยังเล่นต่อได้ ; + เริ่ม startY=-30 เลนกลางแบบเวลาจริง
import sys
from t6lib import *
import t5_nat as N
TRK = r"""(([n]) => { const g = __game; const A = g.actors.carLeft, B = g.actors.motoLeft, P = g.player; let best = 9, bestB = 9, at = null; const ev = [];
  for (let k = 0; k < n; k++) { g.input.btn.brake = g.state === 'drive' ? 1 : 0; g.input.btn.accel = 0; const s0 = g.state; window.__upd(1/60); if (g.state !== s0) ev.push([k, g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +A.position.x.toFixed(2), +(-A.position.z).toFixed(2)]);
    if (A.visible) { const d = window.__vgap(P, A); if (d < best) { best = d; at = [k, g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +A.position.x.toFixed(2), +(-A.position.z).toFixed(2)]; } }
    if (B.visible) bestB = Math.min(bestB, window.__vgap(P, B)); if (g.state === 'question' || g.state === 'repos') break; }
  return {bestA: +best.toFixed(3), at, bestB: +bestB.toFixed(3), ev, A: [+A.position.x.toFixed(2), +(-A.position.z).toFixed(2)]}; })"""
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
TOP = r"""(() => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 0.01, 10, p.z - 2.0); g.camera.lookAt(p.x, 0, p.z - 2.0); g.camera.updateMatrixWorld(true); return 1; })()"""
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev("window.__obst = (o) => ({pole: 9, ring: 9, uPier: 9, sign: null})")
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    for (X, Y) in [(-1.5, -9), (-1.5, -10), (-1.5, -12), (-1.5, -6), (-1.5, -4.5), (0, -14), (-1.0, -8)]:
        await t.ev(N.SEED, 40); await t.ev(N.RESET, [Y, X]); await t.ev("(()=>{const g=__game; g.v=1.0; return 1;})()")
        r = await t.ev(TRK, [60 * 25]); print('TRK', X, Y, J(r), flush=True)
        if (X, Y) == (-1.5, -9):
            # ภาพตอน A ใกล้สุด: รันใหม่ถึงเฟรมนั้น
            await t.ev(N.SEED, 40); await t.ev(N.RESET, [Y, X]); await t.ev("(()=>{const g=__game; g.v=1.0; return 1;})()")
            k = r['at'][0] if r['at'] else 0
            await t.ev(f"(()=>{{const g=__game; for(let i=0;i<={k};i++){{ g.input.btn.brake = g.state==='drive'?1:0; window.__upd(1/60);}} return 1;}})()")
            await t.ev(TOP); await t.shot('A6b_closest_top', 300); await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); return 1;})()")
        st = await t.ev("__game.state")
        if st in ('repos',): await t.pg.wait_for_function("__game.state==='question'", timeout=30000)
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
        sp = await t.ev("__game.stopPos"); circ = await t.ev(N.CIRC); print('CHOOSE', X, Y, J(sp), J({k: v['inCircle'] for k, v in circ.items() if k in 'ABC'}), flush=True)
        if (X, Y) == (-1.5, -9): await t.shot('A6b_choose', 300)
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, sp['X'], sp['Y']]); m = await t.ev(N.PLAY)
            print('PLAY', X, Y, kind, J({'hitT': m['hitT'], 'atHit': m['atHit'], 'postMin': m['postMin'], 'oth': m['otherPairsMin']}), flush=True)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
run(go)
