# รอบ 6: จุดต่ำสุดจาก vertex จริง (ไม่ใช่กรอบ — กรอบของล้อที่หมุนแล้วต่ำกว่าจริง) ทุกคันในคลิป A/B/C/safe 2 จุดหยุด + หลังขับธรรมชาติ (ล้อหมุนมาแล้ว)
from t6lib import *
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
SCAN = r"""(() => { const g = __game, an = window.__an; const V = g.player.position.constructor; const objs = {player: g.player, motoLeft: g.actors.motoLeft, carLeft: g.actors.carLeft, carOpposite: g.actors.carOpposite};
  const low = (obj) => { obj.updateMatrixWorld(true); let m = 1e9, nm = null; const v = new V(); obj.traverse(o => { if (!o.isMesh || !o.visible || o.name === 'blob') return; let vis = true; for (let q = o; q; q = q.parent) if (!q.visible) { vis = false; break; } if (!vis) return; const pa = o.geometry.attributes.position; const st = Math.max(1, Math.floor(pa.count / 1500));
      for (let i = 0; i < pa.count; i += st) { v.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); if (v.y < m) { m = v.y; nm = o.name; } } }); return [m, nm]; };
  const res = {}; for (const n in objs) res[n] = {min: 9, t: null, part: null}; let k = 0;
  while (!an.done && k++ < 1500) { an.update(1/60); if (k % 4) continue; for (const n in objs) { if (!objs[n].visible) continue; const [m, nm] = low(objs[n]); const r = res[n]; if (m < r.min) { r.min = +m.toFixed(3); r.t = +an.t.toFixed(2); r.part = nm; } } }
  return res; })()"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    # หมุนล้อทุกคันไปมุมสุ่มก่อน (เหมือนหลังขับมาแล้ว)
    await t.ev("(()=>{ const g=__game; g.scene.traverse(o=>{ if(o.userData&&o.userData.spin) for(const w of o.userData.spin) w.rotation.x = 1.234 + Math.random()*3; }); return 1; })()")
    for (X, Y) in [(1.0, -5), (2.0, -8)]:
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, X, Y]); r = await t.ev(SCAN); print('SINK', X, Y, kind, J(r), flush=True)
    await t.close()
run(go)
