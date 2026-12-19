# รอบ 2: ภาพมุมใกล้ ณ จังหวะชน (A/B/C) และจังหวะที่รถคู่อื่นซ้อนกันมากสุด
import json, sys
from t2lib import *

SETUP = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); g.anim = g.buildAnim(kind); g.animKind = kind; window.__an = g.anim; return g.anim.movers.length; })"""
# เดินจนถึงเงื่อนไข: mode 'hit' = เฟรมชน ; mode 'pair' = เฟรมที่คู่ a-b ซ้อนมากสุด (เดินทั้งภาพ แล้วเล่นใหม่ถึงเวลานั้น)
RUN_TO = r"""(([mode, a, b, tStop]) => { const g = __game; const an = window.__an; const P = g.player; const get = (n) => n === 'player' ? P : g.actors[n];
  let best = {gap: 9, t: null};
  for (let k = 0; k < 60 * 20 && !an.done; k++) { an.update(1/60);
    if (mode === 'hit' && an.hitT !== null) break;
    if (mode === 'pair') { const gp = window.__gap2(get(a), get(b)); if (gp < best.gap) best = {gap: +gp.toFixed(3), t: +an.t.toFixed(2)}; }
    if (mode === 't' && an.t >= tStop) break; }
  const other = an.hit ? an.hit.other.obj : null;
  return {t: +an.t.toFixed(2), hitT: an.hitT, gap: other ? +window.__gap2(P, other).toFixed(3) : null, best,
    otherName: other ? (Object.entries(g.actors).find(([k, v]) => v === other) || ['?'])[0] : null}; })"""
CAM = r"""(([a, b, dx, dy, dz]) => { const g = __game; const get = (n) => n === 'player' ? g.player : g.actors[n]; g.camMode = 'free';
  const A = get(a).position, B = get(b).position; const m = A.clone().add(B).multiplyScalar(0.5);
  g.camera.position.set(m.x + dx, dy, m.z + dz); g.camera.lookAt(m.x, 0.6, m.z); return [m.x, m.z]; })"""

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM)
    await to_choose(t)
    cases = [('A', 2.6, -7.5), ('C', 2.6, -7.5), ('B', 2.6, -7.5), ('A', 0.5, -5)]
    for kind, X, Y in cases:
        await t.ev(SETUP, [kind, X, Y])
        r = await t.ev(RUN_TO, ['hit', None, None, 0])
        print('HIT', kind, X, Y, json.dumps(r), flush=True)
        on = r['otherName']
        for i, (dx, dy, dz) in enumerate([(-3.0, 1.6, 3.0), (2.5, 1.2, -2.5), (0.01, 5.0, 0.0)]):
            await t.ev(CAM, ['player', on, dx, dy, dz]); await t.shot(f'hit_{kind}_X{X}_Y{Y}_v{i}', 500)
    # B ที่ X 0.5 Y -7.5: มอไซค์ B กับรถเก๋ง A ซ้อนกัน
    await t.ev(SETUP, ['B', 0.5, -7.5])
    r = await t.ev(RUN_TO, ['pair', 'motoLeft', 'carLeft', 0]); print('PAIR B 0.5 -7.5', json.dumps(r), flush=True)
    await t.ev(SETUP, ['B', 0.5, -7.5])
    r2 = await t.ev(RUN_TO, ['t', None, None, r['best']['t']]); print('PAIR at', json.dumps(r2), flush=True)
    for i, (dx, dy, dz) in enumerate([(-3.5, 1.8, 3.5), (3.0, 1.5, -3.0), (0.01, 6.0, 0.0)]):
        await t.ev(CAM, ['motoLeft', 'carLeft', dx, dy, dz]); await t.shot(f'B_X0.5_Y-7.5_moto_car_overlap_v{i}', 500)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()

if __name__ == "__main__": run(go)
