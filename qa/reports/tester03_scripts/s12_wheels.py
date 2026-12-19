# tester03 r1 — รถทุกแบบ + คนขี่ ทุกมุม (หน้า หลัง ซ้าย ขวา 3/4 บน ใต้ ระดับพื้น) ระยะ 1.5 ม. และ 5 ม. จากผิวรถ
# ย้ายรถแต่ละคันไปวางกลางถนนช่วง Y -140 (นอกสะพาน แสงกลางวัน) ทีละคัน ใช้แค่ในหน้าทดสอบ ไม่แตะไฟล์เกม
from t03lib import *
D = f'{IMG}/wheels'
LIST = r"""(() => { const g = __game; const out = []; let i = 0; window.__veh = [];
  const add = (o, tag) => { o.updateMatrixWorld(true); const b = new window.__THREE.Box3(); o.traverse(m => { if (m.isMesh && m.name !== 'blob' && m.visible) b.expandByObject(m); });
    const s = b.getSize(new window.__THREE.Vector3()); window.__veh.push(o); out.push({i: i++, tag, sx: +s.x.toFixed(2), sy: +s.y.toFixed(2), sz: +s.z.toFixed(2), rider: !!(o.userData.rider && o.userData.rider.visible), names: (() => { const r = []; o.traverse(m => { if (m.isMesh && r.length < 4) r.push(m.name); }); return r.join('|'); })()}); };
  add(g.player, 'player'); for (const [k, a] of Object.entries(g.actors)) { a.visible = true; add(a, 'actor_' + k); }
  for (const c of g.scene.children) if (c.userData && c.userData.size && c !== g.player && !Object.values(g.actors).includes(c)) add(c, 'scene');
  return out; })()"""

PLACE = r"""((i) => { const g = __game; for (const [k, a] of Object.entries(g.actors)) a.visible = false;
  const o = window.__veh[i]; window.__save = window.__save || {}; if (!window.__save[i]) window.__save[i] = [o.position.clone(), o.rotation.clone(), o.visible];
  o.visible = true; if (o.userData.rider && i !== 0) {} o.position.set(-2.0, 0, 140); o.rotation.set(0, 0, 0); if (o.userData.tilt) o.userData.tilt.rotation.set(0,0,0);
  if (i === 0) { g.pos = {X: -2.0, Y: -140}; g.heading = 0; g.phi = 0; g.syncPlayer(); g.setRiderVisible(true); }
  else { g.pos = {X: 3.5, Y: -150}; g.syncPlayer(); g.player.visible = false; }
  // ซ่อนรถอื่นที่อยู่ใกล้จุดถ่าย
  window.__hidden = []; for (let j = 0; j < window.__veh.length; j++) { const q = window.__veh[j]; if (j !== i && q.visible && q.position.distanceTo(o.position) < 14) { q.visible = false; window.__hidden.push(q); } }
  (g.npcs||[]).forEach(n => { if (n.obj !== o && n.obj.position.distanceTo(o.position) < 14) { n.obj.visible = false; window.__hidden.push(n.obj); } });
  g.world.follow(o.position); o.updateMatrixWorld(true);
  const b = new window.__THREE.Box3(); o.traverse(m => { if (m.isMesh && m.name !== 'blob' && m.visible) b.expandByObject(m); });
  return {min: b.min.toArray(), max: b.max.toArray()}; })"""
RESTORE = r"""((i) => { const o = window.__veh[i]; const s = window.__save[i]; o.position.copy(s[0]); o.rotation.copy(s[1]); o.visible = s[2]; for (const q of window.__hidden) q.visible = true; })"""



SPININFO = r"""((i) => { const g = __game; const T = window.__THREE; const o = window.__veh[i]; const sp = o.userData.spin || [];
  const tilt = o.userData.tilt || o; tilt.updateMatrixWorld(true); const inv = new T.Matrix4().copy(tilt.matrixWorld).invert();
  const bb = (w) => { const b = new T.Box3(); w.updateMatrixWorld(true); w.traverse(m => { if (m.isMesh) { const p = m.geometry.attributes.position; const v = new T.Vector3();
      for (let k = 0; k < p.count; k += 3) { v.fromBufferAttribute(p, k).applyMatrix4(m.matrixWorld).applyMatrix4(inv); b.expandByPoint(v); } } }); return b; };
  return sp.map(w => { const a = bb(w); const r0 = w.rotation.x; w.rotation.x += Math.PI / 2; const b = bb(w); w.rotation.x = r0;
    return {c: w.position.toArray().map(x => +x.toFixed(3)), r: +(w.userData.r || 0).toFixed(3), wobble: +Math.max(Math.abs(a.min.y - b.min.y), Math.abs(a.max.y - b.max.y), Math.abs(a.min.z - b.min.z), Math.abs(a.max.z - b.max.z)).toFixed(3), minY: +a.min.y.toFixed(3)}; }); })"""
MOVE = r"""(([i, d]) => { const g = __game; const o = window.__veh[i]; const f = new window.__THREE.Vector3(0, 0, -1).applyQuaternion(o.quaternion); o.position.addScaledVector(f, d); o.updateMatrixWorld(true); g.spinWheels(); g.world.follow(o.position); return (o.userData.spin || []).map(w => +w.rotation.x.toFixed(3)); })"""

async def go(p):
    t = T(p, query='startY=-150', vw=1280, vh=720)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    lst = await t.ev(LIST)
    pick = [e for e in lst if e['tag'] != 'scene']; seen = set()
    for e in lst:
        if e['tag'] != 'scene': continue
        kind = 'bike' if e['sx'] < 1.3 else ('van' if e['sy'] > 1.85 else ('pickup' if e['sz'] > 4.9 else 'sedan'))
        e['kind'] = kind
        if kind not in seen: seen.add(kind); pick.append(e)
    for e in pick:
        name = e['tag'] + (('_' + e.get('kind', '')) if e.get('kind') else '') + f"_{e['i']}"
        bb = await t.ev(PLACE, e['i'])
        await t.ev("((i)=>{const o=window.__veh[i]; o.userData._lp=null; __game.spinWheels(); return 1})", e['i'])
        info = await t.ev(SPININFO, e['i']); print(name, 'spin', len(info), info, flush=True)
        (x0, y0, z0), (x1, y1, z1) = bb['min'], bb['max']; cx = (x0 + x1) / 2
        for k in range(4):
            P = await t.ev("((i)=>window.__veh[i].position.toArray())", e['i'])
            # ข้างซ้าย ระยะ 1.3 ม. ต่อล้อ (ล้อหน้า/หลัง) + ภาพข้างทั้งคัน
            zf, zr = P[2] + (z0 - P[2]) * 0.62, P[2] + (z1 - P[2]) * 0.62
            vs = [{'p': [x0 - 1.3, 0.4, zf], 'l': [x0, 0.35, zf], 'fov': 45, 'player': e['tag'] == 'player'},
                  {'p': [x0 - 1.3, 0.4, zr], 'l': [x0, 0.35, zr], 'fov': 45, 'player': e['tag'] == 'player'},
                  {'p': [x1 + 1.3, 0.4, zf], 'l': [x1, 0.35, zf], 'fov': 45, 'player': e['tag'] == 'player'},
                  {'p': [x0 - 3.5, 0.8, P[2]], 'l': [cx, 0.5, P[2]], 'fov': 55, 'player': e['tag'] == 'player'}]
            await multi(t, vs, 2, 2, [f'{D}/{name}/{k}_{n}.jpg' for n in ('lf', 'lr', 'rf', 'side')])
            rot = await t.ev(MOVE, [e['i'], 0.17]); print(' step', k, rot, flush=True)
            await t.ev("(()=>{const g=__game; return 1})()")
            x0 += 0; z0 -= 0.17; z1 -= 0.17
        await t.ev(RESTORE, e['i'])
    print('errs', t.errs[:5]); await t.close()
run(go)
