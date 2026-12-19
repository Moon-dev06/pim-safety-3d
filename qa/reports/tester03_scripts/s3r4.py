# tester03 r1 — มุมฉาก: Street View ทุกมุม (ค่าเดียวกับ tester02 r2) + มุมไกล/ย้อนหลัง/ใต้สะพาน/ขอบโลก ที่ 1280x720 HFOV 90
from t03lib import *
D = f'{IMG}/scene'
SV = {
 'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)), 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
 'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)), 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
 'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)), 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
 'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)), 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
 'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)), 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)), 'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
 # เพิ่มของ tester03
 'x_far150_air': ((-2.0, -150.0, 25.0), (6.0, 0.0, 0.0)), 'x_junction_top': ((8.0, -5.0, 70.0), (8.0, 8.0, 0.0)),
 'x_lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)), 'x_under_deck_up': ((8.0, -60.0, 1.6), (8.5, -50.0, 8.0)),
 'x_under_deck_uturn': ((6.0, 18.0, 1.6), (12.0, 30.0, 6.0)), 'x_end_north': ((0.0, 120.0, 2.0), (0.0, 200.0, 2.0)),
 'x_end_south': ((-2.0, -195.0, 2.0), (-2.0, -260.0, 2.0)), 'x_west_soi': ((-6.0, -2.0, 2.0), (-60.0, -2.0, 2.0)),
 'x_east_far': ((24.0, 0.0, 2.0), (90.0, 0.0, 2.0)), 'x_footpath_r_-60': ((3.6, -62.0, 1.4), (3.6, -40.0, 0.3)),
 'x_footpath_l_-60': ((-6.8, -62.0, 1.4), (-7.5, -40.0, 0.3)), 'x_stop_pov_wide': ((1.0, -6.0, 1.45), (3.0, 20.0, 1.2)),
 'x_police_top': ((7.4, 30.0, 18.0), (7.4, 34.6, 0.0)),
 'x_uturn_pier_r': ((10.0, 16.0, 1.6), (17.0, 32.0, 3.0)), 'x_warehouse_lot': ((-6.5, -18.0, 2.0), (-30.0, -2.0, 1.0)),
 'x_police_front': ((2.0, 22.0, 1.6), (9.0, 33.0, 1.6)), 'x_under_deck_mid': ((0.0, -40.0, 1.5), (1.0, 0.0, 5.0)),
 'x_trees_left_-120': ((-5.0, -120.0, 1.6), (-12.0, -100.0, 3.0)), 'x_trees_right_-120': ((2.0, -120.0, 1.6), (12.0, -100.0, 3.0)), 'x_air_back': ((10.0, 60.0, 30.0), (0.0, -60.0, 0.0)),
}
KEEP = ['sv_150','sv_uturn','sv_forward','sv_left','sv_tyreplus','sv_65r','sv_back','police_close','x_under_deck_up','x_under_deck_mid','x_far150_air','x_lookback_stop','x_warehouse_lot','x_trees_right_-120','x_uturn_pier_r','x_end_north']
SV = {k: v for k, v in SV.items() if k in KEEP}
SV['x_parked_under_bridge'] = ((2.0, -75.0, 1.5), (9.0, -50.0, 0.8))
SV['x_sv150_trees_close'] = ((-4.0, -152.0, 2.2), (-9.0, -162.0, 4.0))
SV['x_sv150_trees_left'] = ((-3.0, -150.0, 2.4), (-14.0, -160.0, 4.5))
SV['x_sv150_trees_right'] = ((-3.0, -150.0, 2.4), (6.0, -165.0, 4.5))
SV['x_svleft_lowleft'] = ((-4.2, -4.0, 2.4), (-14.0, -6.0, 0.0))
SV['x_svleft_down'] = ((-4.2, -4.0, 2.4), (-9.0, -1.0, 0.0))
SV['x_lookback_rear_mid'] = ((1.5, -5.0, 1.6), (1.0, -100.0, 3.0))
SV['x_look_up_sky'] = ((1.5, -5.0, 1.6), (1.5, 30.0, 40.0))
SV['x_xwalk_pole'] = ((-1.0, -6.0, 1.6), (-7.0, 1.2, 2.0))
SV['x_sv150_right_hedge'] = ((-3.0, -150.0, 1.6), (-9.0, -165.0, 1.0))
async def go(p):
    t = T(p, query='startY=-30', vw=1280, vh=720)
    await t.open(start=False); await t.pg.wait_for_timeout(1500)
    await t.pg.screenshot(path=f'{IMG}/title_1280.png')
    await t.ev("document.querySelector('#intro .hit').click()")
    await t.pg.wait_for_function("__game.state==='drive'", timeout=60000)
    await t.ev(FREEZE)
    await t.ev(NOLOOP); await t.ev(MULTI)
    await t.hud(False)
    vf = 2 * math.degrees(math.atan(math.tan(math.radians(45)) * 720 / 1280))
    for n, ((px, py, pz), (lx, ly, lz)) in SV.items():
        await t.ev(f"(()=>{{const g=__game; g.pos.X={px}; g.pos.Y={py}; g.syncPlayer(); g.world.follow(g.player.position); return 1}})()")
        url = await t.ev(f"window.__grab({px},{pz},{-py},{lx},{lz},{-ly},{vf},false)")
        save_url(url, f'{D}/{n}.jpg'); print('shot', n, flush=True)
    # ระบุวัตถุที่มุมล่างซ้ายของ sv_left (ยิงรังสีจากกล้องผ่านพิกเซล)
    PICK = r'''(([px,py,pz,lx,ly,lz,vf,pts]) => { const g = __game; const T = window.__THREE; const cam = new T.PerspectiveCamera(vf, innerWidth/innerHeight, 0.1, 900);
      cam.position.set(px,py,pz); cam.lookAt(lx,ly,lz); cam.updateMatrixWorld(true); const rc = new T.Raycaster(); const out = [];
      for (const [u,v] of pts) { rc.setFromCamera(new T.Vector2(u*2-1, -(v*2-1)), cam); const hs = rc.intersectObjects(g.scene.children, true).filter(h => h.object.visible);
        const h = hs[0]; let n = h ? h.object : null; const chain = []; while (n && chain.length < 4) { chain.push((n.name||n.type).slice(0,30)); n = n.parent; }
        out.push([u, v, h ? +h.distance.toFixed(2) : null, h ? h.point.toArray().map(x=>+x.toFixed(2)) : null, chain.join('<'), h && h.object.material ? (h.object.material.name||'') + ' ' + (h.object.material.color ? h.object.material.color.getHexString() : '') : '']); }
      return out; })'''
    pts = [(u / 20, v / 20) for u in range(0, 9) for v in range(12, 20)]
    (px, py, pz), (lx, ly, lz) = SV['sv_left']
    pk = await t.ev(PICK, [px, pz, -py, lx, lz, -ly, vf, pts])
    json.dump(pk, open(f'{IMG}/svleft_pick.json', 'w'), ensure_ascii=False, indent=0)
    for x in pk: print('PICK', x, flush=True)
    GH = r'''(() => { const g = __game; const T = window.__THREE; const veh = new Set();
      g.scene.traverse(o => { if (o.userData && o.userData.size) o.traverse(m => veh.add(m)); }); g.player.traverse(m => veh.add(m));
      const meshes = []; g.scene.traverse(o => { if (o.isMesh && !veh.has(o) && !(o.material && o.material.isShadowMaterial) && o.name !== 'blob') meshes.push(o); });
      const rc = new T.Raycaster(); const out = [];
      for (const X of [-6.0, -3.6, -1.6, 1.0, 3.2, 15.9, 19.5, 23.1]) for (let Y = -200; Y <= 140; Y += 10) {
        rc.set(new T.Vector3(X, 3.0, -Y), new T.Vector3(0, -1, 0)); rc.far = 6; const h = rc.intersectObjects(meshes, false)[0];
        out.push([X, Y, h ? +h.point.y.toFixed(3) : null, h ? h.object.name.slice(0, 20) : '']); }
      return out; })()'''
    gh = await t.ev(GH)
    json.dump(gh, open(f'{IMG}/ground_heights.json', 'w'))
    bad = [x for x in gh if x[2] is None or abs(x[2]) > 0.03]
    print('GROUND n', len(gh), 'off>3cm', len(bad), bad[:40])
    print('errs', t.errs[:5]); await t.close()
run(go)
