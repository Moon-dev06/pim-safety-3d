# รอบ 6b: ล้อทุกรุ่นรถอยู่ในซุ้มล้อไหม — ทุกวัตถุที่มีล้อแยก (userData.spin) เลือก 1 คันต่อรุ่น ถ่ายมุมข้างทั้ง 2 ด้าน + ตำแหน่งดุมในกรอบรถ
from t6lib import *
from PIL import Image
LIST = r"""(() => { const g = __game; const out = []; const nm = o => o === g.player ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || [null])[0]; let i = 0;
  g.scene.traverse(o => { if (!o.userData || !o.userData.spin) return; o.updateMatrixWorld(true); const inv = o.matrixWorld.clone().invert(); const V = o.position.constructor;
    const ws = o.userData.spin.map(w => { const c = new V().setFromMatrixPosition(w.matrixWorld).applyMatrix4(inv); return [+c.x.toFixed(2), +c.y.toFixed(2), +c.z.toFixed(2), +(w.userData.r || 0).toFixed(2)]; });
    const b = new (g.player.position.constructor)(); o.userData.__id = i; out.push({id: i++, name: nm(o) || o.name || '?', n: ws.length, ws, pos: [+o.position.x.toFixed(1), +(-o.position.z).toFixed(1)], vis: o.visible}); }); return out; })()"""
CAM = r"""(([id, side, dist]) => { const g = __game; let o = null; g.scene.traverse(q => { if (q.userData && q.userData.__id === id && q.userData.spin) o = q; }); o.visible = true; o.updateMatrixWorld(true);
  const V = o.position.constructor; const p = new V().setFromMatrixPosition(o.matrixWorld); const q = o.getWorldQuaternion(new o.quaternion.constructor()); const s = new V(1, 0, 0).applyQuaternion(q);
  g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(p.x + s.x * side * dist, p.y + 0.6, p.z + s.z * side * dist); g.camera.lookAt(p.x, p.y + 0.5, p.z); g.camera.fov = 45; g.camera.updateProjectionMatrix(); g.camera.updateMatrixWorld(true);
  for (const id2 of ['hud','hotspots','ask','timer','caption','modal']) { const e = document.getElementById(id2); if (e) e.style.visibility = 'hidden'; } return 1; })"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev("(()=>{const g=__game; g.stopPos={X:1,Y:-5}; g.pos={X:1,Y:-5}; g.heading=0; g.resetToChoice(); return 1;})()")
    L = await t.ev(LIST)
    groups = {}
    for o in L:
        key = (o['name'] if o['name'] in ('player', 'carLeft', 'motoLeft', 'carOpposite') else 'npc') + f"_n{o['n']}_r{o['ws'][0][3] if o['ws'] else 0}"
        print('OBJ', key, J(o), flush=True)
        groups.setdefault(key, o)
    out = []
    for key, o in groups.items():
        dist = 2.4 if o['n'] <= 2 else 4.2
        for side in (1, -1):
            await t.ev(CAM, [o['id'], side, dist]); out.append(await t.shot(f'W6b_{key}_{side}', 300))
    ims = [Image.open(x).resize((640, 360)) for x in out]; S = Image.new('RGB', (1280, 360 * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims): S.paste(im, ((i % 2) * 640, (i // 2) * 360))
    S.save(f'{t01lib.IMG}/W6b_sheet.jpg', quality=85)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
run(go)
