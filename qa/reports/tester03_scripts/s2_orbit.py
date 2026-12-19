# tester03 r1 — รถทุกแบบ + คนขี่ ทุกมุม (หน้า หลัง ซ้าย ขวา 3/4 บน ใต้ ระดับพื้น) ระยะ 1.5 ม. และ 5 ม. จากผิวรถ
# ย้ายรถแต่ละคันไปวางกลางถนนช่วง Y -140 (นอกสะพาน แสงกลางวัน) ทีละคัน ใช้แค่ในหน้าทดสอบ ไม่แตะไฟล์เกม
from t03lib import *
D = f'{IMG}/orbit'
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


def views(bb, d):
    (x0, y0, z0), (x1, y1, z1) = bb
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    hx, hy, hz = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    c = [cx, cy, cz]; h = max(0.9, cy + 0.2)
    def v(px, py, pz, l=c, fov=50): return {'p': [px, py, pz], 'l': l, 'fov': fov}
    # หน้า = -z (รถหันไป -z = +Y blender)
    return [
        ('front', v(cx, h, cz - hz - d)), ('rear', v(cx, h, cz + hz + d)),
        ('left', v(cx - hx - d, h, cz)), ('right', v(cx + hx + d, h, cz)),
        ('fl34', v(cx - (hx + d) * 0.72, h + 0.6, cz - (hz + d) * 0.72)), ('rr34', v(cx + (hx + d) * 0.72, h + 0.6, cz + (hz + d) * 0.72)),
        ('top', v(cx + 0.01, y1 + d + 0.6, cz + 0.4, c, 60)), ('under', v(cx + 0.01, -0.9 - d * 0.3, cz + 0.6, [cx, 0, cz], 70)),
        ('lowleft', v(cx - hx - d, 0.12, cz, [cx, 0.15, cz], 45)),
    ]


async def go(p):
    t = T(p, query='startY=-150', vw=1920, vh=1080)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    lst = await t.ev(LIST)
    json.dump(lst, open(f'{IMG}/orbit_list.json', 'w'), indent=1)
    for e in lst: print(e)
    # เลือก: player, actors, และ scene อย่างละหนึ่งต่อแบบ (ขนาด)
    pick = [e for e in lst if e['tag'] != 'scene']
    seen = set()
    for e in lst:
        if e['tag'] != 'scene': continue
        kind = 'bike' if e['sx'] < 1.3 else ('van' if e['sy'] > 1.85 else ('pickup' if e['sz'] > 4.9 else 'sedan'))
        e['kind'] = kind
        if kind not in seen: seen.add(kind); pick.append(e)
    for e in pick:
        name = e['tag'] + (('_' + e.get('kind', '')) if e.get('kind') else '') + f"_{e['i']}"
        bb = await t.ev(PLACE, e['i'])
        for d in (1.5, 5.0):
            vs = views((bb['min'], bb['max']), d)
            if e['tag'] != 'player':
                for x in vs: x[1]['player'] = False
            await multi(t, [x[1] for x in vs], 3, 3, [f'{D}/{name}/d{d}_{x[0]}.jpg' for x in vs])
        if e['tag'] == 'player' or (e.get('rider')):
            # หัว/หมวก/เสื้อ ระยะ 1.0 ม. จากหัว
            hy = bb['max'][1] - 0.15; cx = (bb['min'][0] + bb['max'][0]) / 2; cz = (bb['min'][2] + bb['max'][2]) / 2 + 0.25
            hv = [('head_front', [cx, hy, cz - 1.1]), ('head_left', [cx - 1.1, hy, cz]), ('head_rear', [cx, hy, cz + 1.1]), ('head_right', [cx + 1.1, hy, cz]),
                  ('torso_front', [cx, hy - 0.35, cz - 1.0]), ('torso_rear', [cx, hy - 0.35, cz + 1.0])]
            await multi(t, [{'p': q, 'l': [cx, hy - (0.35 if 'torso' in n else 0.05), cz], 'fov': 40, 'player': e['tag'] == 'player'} for n, q in hv], 3, 2, [f'{D}/{name}/{n}.jpg' for n, _ in hv])
        await t.ev(RESTORE, e['i'])
        print('done', name, flush=True)
    print('errs', t.errs[:5]); await t.close()

run(go)
