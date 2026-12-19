# รอบ 5: ชิ้นไหนของรถเรา/มอไซค์ B/รถเก๋งที่ต่ำกว่าพื้น (minY < 0) — ชื่อเมช์ + จุดต่ำสุด + ความสูงพื้นที่ตำแหน่งนั้น
from t5lib import *
LOW = r"""(() => { const g = __game; const V = g.player.position.constructor; const out = {};
  for (const [nm, obj] of [['player', g.player], ['motoLeft', g.actors.motoLeft], ['carLeft', g.actors.carLeft], ['carOpposite', g.actors.carOpposite]]) { obj.updateMatrixWorld(true); const rows = [];
    obj.traverse(o => { if (!o.isMesh || !o.visible) return; const pa = o.geometry.attributes.position; let m = 1e9, at = null; const v = new V();
      for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); if (v.y < m) { m = v.y; at = [+v.x.toFixed(2), +(-v.z).toFixed(2)]; } }
      rows.push([o.name || o.type, o.material && o.material.name, +m.toFixed(3), at, pa.count, o.material && (o.material.transparent || o.material.opacity < 1) ? 'transp' : '']); });
    rows.sort((a, b) => a[2] - b[2]); out[nm] = {pos: [+obj.position.x.toFixed(2), +obj.position.y.toFixed(3), +(-obj.position.z).toFixed(2)], low: rows.slice(0, 6)}; }
  return out; })()"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev(STEP, [60 * 30, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; }", ['question']])
    await t.ev("(()=>{const g=__game; g.setRiderVisible(true); return 1;})()")
    print('LOW stop', J(await t.ev(LOW)), flush=True)
    await t.close()
run(go)
