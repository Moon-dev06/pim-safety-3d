# tester03 r6 — รถเรา Vespa + คนขี่ Remy ทุกมุม (หยุด=เท้าลง / วิ่ง=เท้าขึ้น / เอียง) + มุมคนขี่ (มือ/กระจก/เข็ม) + จอมือถือ
# ใช้: python3 v6_rider.py W H tag   (ขี่ด้วย update จริงของเกม)
from t03lib import *
W, H, TAG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; MOB = W < 1000
D = f'{IMG}/rider6_{TAG}'
def orbit_views(c, d, hy):
    out = []
    for k in range(8):
        a = k * math.pi / 4
        out.append((f'a{k*45:03d}', {'p': [c[0] + math.sin(a) * d, hy, c[2] + math.cos(a) * d], 'l': c, 'fov': 45}))
    return out
POSE = r"""(() => { const g = __game; const T = window.__THREE; const r = g.player.userData.rider; const out = {st: g.state, v: +(g.v*3.6).toFixed(1), phi: +g.phi.toFixed(3), Y: +g.pos.Y.toFixed(2), X: +g.pos.X.toFixed(2)};
  const bones = {}; if (r) r.traverse(o => { if (o.isBone && /LeftFoot$|RightFoot$|LeftHand$|RightHand$|Head$/.test(o.name)) { const p = o.getWorldPosition(new T.Vector3()); bones[o.name.replace('mixamorig','')] = p.toArray().map(x => +x.toFixed(3)); } });
  out.bones = bones; const pp = g.player.position; out.p = [pp.x, pp.y, pp.z].map(x => +x.toFixed(3)); out.minY = window.__minY ? window.__minY(g.player) : null; return out; })()"""
async def shots(t, tag):
    pose = await t.ev(POSE); print(tag, json.dumps(pose), flush=True)
    c = [pose['p'][0], 0.75, pose['p'][2]]
    vs = orbit_views(c, 2.6, 1.3) + [('low_left', {'p': [c[0] - 2.4, 0.15, c[2]], 'l': [c[0], 0.2, c[2]], 'fov': 45}),
                                       ('top', {'p': [c[0] + 0.01, 4.2, c[2] + 0.5], 'l': c, 'fov': 50})]
    await multi(t, [v for _, v in vs[:9]], 3, 3, [f'{D}/{tag}/{n}.jpg' for n, _ in vs[:9]])
    await multi(t, [v for _, v in vs[9:]] + [vs[9][1]] * 2, 2, 2, [f'{D}/{tag}/{n}.jpg' for n, _ in vs[9:]] + [None, None])
    b = pose['bones']; hd = b.get('Head', [c[0], 1.45, c[2]]); lh = b.get('LeftHand', c); rh = b.get('RightHand', c); lf = b.get('LeftFoot', c); rf = b.get('RightFoot', c)
    cl = [('head_front', [hd[0], hd[1] + 0.05, hd[2] - 1.0], hd), ('head_side', [hd[0] - 1.0, hd[1], hd[2]], hd), ('head_rear', [hd[0], hd[1] + 0.1, hd[2] + 1.0], hd),
          ('handL', [lh[0] - 0.5, lh[1] + 0.35, lh[2] - 0.35], lh), ('handR', [rh[0] + 0.5, rh[1] + 0.35, rh[2] - 0.35], rh), ('hands_front', [c[0], 1.25, c[2] - 1.2], [c[0], 1.0, c[2] - 0.3]),
          ('footL', [lf[0] - 0.9, 0.35, lf[2] - 0.3], lf), ('footR', [rf[0] + 0.9, 0.35, rf[2] - 0.3], rf), ('mirrors_front', [c[0], 1.2, c[2] - 1.6], [c[0], 1.05, c[2] - 0.6])]
    await multi(t, [{'p': p, 'l': l, 'fov': 40} for _, p, l in cl], 3, 3, [f'{D}/{tag}/c_{n}.jpg' for n, _, _ in cl])
    return pose
async def go(p):
    t = T(p, query='startY=-150', vw=W, vh=H, mobile=MOB)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    os.makedirs(D, exist_ok=True)
    # 1) มุมคนขี่ตอนวิ่ง (HUD + กระจก + เข็ม)
    r = await t.ev(STEP, [60 * 6, "(g)=>{ if(g.state==='drive'){ g.heading=0; g.phi=0; g.input.btn.accel = g.v<8.3?1:0; } }", None]); print('run', r, flush=True)
    await gshot(t, f'{D}/pov_run30.png')
    url = await t.ev("window.__grabGame()"); save_url(url, f'{D}/pov_run30_nohud.jpg')
    pr = await shots(t, 'moving')
    # 2) เอียง (phi) ระหว่างวิ่ง — กล้องนอก + POV
    await t.ev("(()=>{const g=__game; g.phi=0.28; g.syncPlayer(); return 1})()")
    await t.ev(STEP, [2, "(g)=>{ g.phi=0.28; g.input.btn.accel=1; }", None])
    await gshot(t, f'{D}/pov_lean.png'); await shots(t, 'lean')
    # 3) เบรกจนหยุด แล้วรอ 1.5 วิ (เท้าลง)
    r = await t.ev(STEP, [60 * 8, "(g)=>{ if(g.state==='drive'){ g.heading=0; g.phi=0; g.input.btn.accel=0; g.input.btn.brake=1; } }", None]); print('stop', r, flush=True)
    r = await t.ev(STEP, [90, "(g)=>{ g.heading=0; g.phi=0; g.input.btn.brake=1; }", None]); print('stopped', r, flush=True)
    await gshot(t, f'{D}/pov_stop.png')
    await shots(t, 'stopped')
    # 4) มุมคนขี่ซูมกระจก/เข็ม ที่ความเร็ว 0 (ภาพในกระจกต้องเป็นด้านหลัง ฟ้าอยู่บน)
    print('errs', t.errs[:5], [c for c in t.cons if 'GL Driver' not in c][:10]); await t.close()
run(go)
