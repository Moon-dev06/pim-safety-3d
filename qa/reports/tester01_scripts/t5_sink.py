# รอบ 5: จุดต่ำสุดของรถเรา/มอไซค์ B ระหว่างคลิป (minY < 0 = ส่วนของรถจมใต้พื้น) — เวลาไหน ชิ้นไหน + ภาพมุมพื้น
from t5lib import *
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
SCAN = r"""((names) => { const g = __game, an = window.__an; const V = g.player.position.constructor; const objs = {player: g.player, motoLeft: g.actors.motoLeft, carLeft: g.actors.carLeft, carOpposite: g.actors.carOpposite};
  const low = (obj) => { obj.updateMatrixWorld(true); let m = 1e9, nm = null; const v = new V(); obj.traverse(o => { if (!o.isMesh || !o.visible || o.name === 'blob') return; const pa = o.geometry.attributes.position; const st = Math.max(1, Math.floor(pa.count / 1500));
      for (let i = 0; i < pa.count; i += st) { v.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); if (v.y < m) { m = v.y; nm = o.name; } } }); return [m, nm]; };
  const res = {}; for (const n of names) res[n] = {min: 9, t: null, part: null, series: []}; let k = 0;
  while (!an.done && k++ < 1500) { an.update(1/60); if (k % 6) continue; for (const n of names) { const [m, nm] = low(objs[n]); const r = res[n]; if (k % 30 === 0) r.series.push([+an.t.toFixed(1), +m.toFixed(3), +(objs[n].rotation.z * 57.3).toFixed(0)]); if (m < r.min) { r.min = +m.toFixed(3); r.t = +an.t.toFixed(2); r.part = nm; r.rot = [+(objs[n].rotation.x*57.3).toFixed(0), +(objs[n].rotation.y*57.3).toFixed(0), +(objs[n].rotation.z*57.3).toFixed(0)]; r.pos = [+objs[n].position.x.toFixed(2), +objs[n].position.y.toFixed(3), +(-objs[n].position.z).toFixed(2)]; } } }
  return res; })"""
STEPT = r"""((T) => { const an = window.__an; while (!an.done && an.t < T) an.update(1/60); return +an.t.toFixed(2); })"""
CAMSET = r"""(([tx, ty, ox, oy]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(tx + ox, 0.3, -(ty + oy)); g.camera.lookAt(tx, 0.2, -ty); g.camera.updateMatrixWorld(true); return 1; })"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    for kind in ['safe', 'B', 'A', 'C']:
        await t.ev(SETUP2, [kind, 1.0, -5.0]); r = await t.ev(SCAN, ['player', 'motoLeft'])
        print('SINK', kind, J(r), flush=True)
        if kind in ('safe', 'A'):
            for n in ['player', 'motoLeft']:
                c = r[n]
                if c['min'] < -0.03:
                    await t.ev(SETUP2, [kind, 1.0, -5.0]); await t.ev(STEPT, c['t'])
                    await t.ev(CAMSET, [c['pos'][0], c['pos'][2], 2.6, -0.8]); await t.shot(f'K_{kind}_{n}_ground', 300)
                    await t.ev(CAMSET, [c['pos'][0], c['pos'][2], -2.6, 0.8]); await t.shot(f'K_{kind}_{n}_ground2', 300)
    await t.close()
run(go)
