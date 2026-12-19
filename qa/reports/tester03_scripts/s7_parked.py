# tester03 r3 — รถจอดทุกคัน (ใต้สะพาน ฯลฯ) ถ่ายในที่จริง ไม่ย้ายตำแหน่ง: ซ้าย/ขวา/หน้า/หลัง ระดับพื้น 1.5 ม. + 3/4 ระยะ 5 ม. + บน
# วัด: minY ของ vertex เทียบความสูงพื้นอบแสง (ยิงรังสีที่ 4 มุมล้อ) -> ลอย/จม
from t03lib import *
D = f'{IMG}/parked'
LIST = r"""(() => { const g = __game; const T = window.__THREE; const act = new Set(Object.values(g.actors)); const npc = new Set((g.npcs||[]).map(n => n.obj));
  const ground = []; g.scene.traverse(o => { if (o.isMesh && o.material && /^BAKED_/.test(o.material.name || '')) ground.push(o); });
  const rc = new T.Raycaster(); const gy = (x, z) => { rc.set(new T.Vector3(x, 6, z), new T.Vector3(0, -1, 0)); rc.far = 8; const h = rc.intersectObjects(ground, false)[0]; return h ? +h.point.y.toFixed(3) : null; };
  window.__pk = []; const out = [];
  for (const c of g.scene.children) { if (!c.userData || !c.userData.size || c === g.player || act.has(c) || npc.has(c)) continue;
    c.updateMatrixWorld(true); const b = new T.Box3(); c.traverse(m => { if (m.isMesh && m.name !== 'blob' && m.visible) b.expandByObject(m); });
    const s = b.getSize(new T.Vector3()); let mn = 1e9; for (const v of window.__verts(c, 4000)) mn = Math.min(mn, v.y);
    // ล้อ: มุมกล่องในกรอบรถ
    const sz = c.userData.size; const wheels = []; for (const [dx, dz] of [[-0.4, -0.35], [0.4, -0.35], [-0.4, 0.35], [0.4, 0.35]]) {
      const p = new T.Vector3(dx * (sz.w || s.x), 0, dz * (sz.l || s.z)).applyEuler(c.rotation).add(c.position); wheels.push(gy(p.x, p.z)); }
    window.__pk.push(c);
    out.push({i: window.__pk.length - 1, X: +c.position.x.toFixed(2), Y: +(-c.position.z).toFixed(2), y: +c.position.y.toFixed(3), yaw: +(c.rotation.y * 57.3).toFixed(0),
      size: [+s.x.toFixed(2), +s.y.toFixed(2), +s.z.toFixed(2)], minY: +mn.toFixed(3), groundAtWheels: wheels, min: b.min.toArray(), max: b.max.toArray(), vis: c.visible,
      rider: !!(c.userData.rider && c.userData.rider.visible)}); }
  return out; })()"""
async def go(p):
    t = T(p, query='startY=-150', vw=1280, vh=720)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    await t.ev("(()=>{const g=__game; g.player.visible=false; return 1})()")
    lst = await t.ev(LIST)
    json.dump(lst, open(f'{D}_list.json' if os.path.isdir(D) else f'{IMG}/parked_list.json', 'w'), indent=1)
    for e in lst: print(e, flush=True)
    for e in lst:
        (x0, y0, z0), (x1, y1, z1) = e['min'], e['max']
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; hx, hz = (x1 - x0) / 2, (z1 - z0) / 2; c = [cx, (y0 + y1) / 2, cz]
        await t.ev(f"(()=>{{const g=__game; g.world.follow(new window.__THREE.Vector3({cx},0,{cz})); return 1}})()")
        vs = [{'p': [cx - hx - 1.5, 0.25, cz], 'l': [cx, 0.2, cz], 'fov': 60, 'player': False},
              {'p': [cx + hx + 1.5, 0.25, cz], 'l': [cx, 0.2, cz], 'fov': 60, 'player': False},
              {'p': [cx, 0.25, cz - hz - 1.5], 'l': [cx, 0.2, cz], 'fov': 60, 'player': False},
              {'p': [cx, 0.25, cz + hz + 1.5], 'l': [cx, 0.2, cz], 'fov': 60, 'player': False},
              {'p': [cx - (hx + 5) * 0.72, 1.6, cz - (hz + 5) * 0.72], 'l': c, 'fov': 50, 'player': False},
              {'p': [cx + (hx + 5) * 0.72, 1.6, cz + (hz + 5) * 0.72], 'l': c, 'fov': 50, 'player': False},
              {'p': [cx - hx - 1.5, 1.2, cz - hz - 1.5], 'l': c, 'fov': 60, 'player': False},
              {'p': [cx + hx + 1.5, 1.2, cz + hz + 1.5], 'l': c, 'fov': 60, 'player': False},
              {'p': [cx + 0.01, y1 + 4, cz + 0.3], 'l': c, 'fov': 60, 'player': False}]
        nm = ['low_l', 'low_r', 'low_f', 'low_b', 'd5_34a', 'd5_34b', 'd1.5_34a', 'd1.5_34b', 'top']
        tag = f"{e['i']:02d}_X{e['X']:+.1f}_Y{e['Y']:+.1f}"
        await multi(t, vs, 3, 3, [f'{D}/{tag}/{n}.jpg' for n in nm])
        print('done', tag, flush=True)
    print('errs', t.errs[:5]); await t.close()
run(go)
