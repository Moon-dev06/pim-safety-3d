# tester03 zfight r1 — กวาดทั้งเส้นทาง: POV ทุก 2 ม., กระจกหลัง(เต็มจอ), กล้องไล่หลัง, กล้องคลิป, มุมกว้าง
import sys; sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester03_scripts/zf'); sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester03_scripts/r6')
from ztie6 import *
import math
O = '/home/claude/pim-3d/qa/reports/img/tester03_r6/zf_sweep'
LOG = '/home/claude/pim-3d/qa/reports/tester03_scripts/r6/sweep.jsonl'
which = sys.argv[1]
POVR_STEP = 8
V = []
def PX(Y):  # เส้นทางขี่จริง: เริ่ม X −1.6 (START_X) -> จอดที่เส้น X ~1.5 -> เลี้ยวเข้าช่องกลับรถ
    if Y <= -100: return -1.6
    if Y <= -5: return -1.6 + (1.5 + 1.6) * (Y + 100) / 95
    if Y <= 12: return 1.5 + (Y + 5) * 0.08
    return 2.9 + (Y - 12) * 0.25
if which in ('pov', 'all'):
    for Y in range(-172, 28, 2): V.append((f'povM_Y{Y}', {'mode': 'pov', 'X': round(PX(Y), 2), 'Y': Y}))
if which in ('povR', 'all'):
    for Y in range(-172, 28, POVR_STEP): V.append((f'povR_Y{Y}', {'mode': 'pov', 'X': 2.6, 'Y': Y}))
if which in ('vm', 'all'):
    VMC = {'mirL': ([-0.31, 1.09, -0.02], [-0.31, 1.08, -0.244], 40), 'mirL_obl': ([-0.12, 1.20, -0.05], [-0.31, 1.08, -0.244], 40),
           'mirR': ([0.28, 1.10, -0.02], [0.28, 1.09, -0.244], 40), 'mirR_obl': ([0.10, 1.20, -0.05], [0.28, 1.09, -0.244], 40),
           'gauge': ([-0.01, 1.16, -0.06], [-0.011, 0.98, -0.237], 30), 'gauge_obl': ([0.12, 1.12, -0.10], [-0.011, 0.98, -0.237], 30),
           'gripL': ([-0.15, 1.35, 0.15], [-0.36, 1.05, -0.12], 40), 'gripR': ([0.15, 1.35, 0.15], [0.36, 1.05, -0.12], 40),
           'eye_narrow': ([0, 1.43, 0.238], [0, 1.0, -0.6], 40), 'eye_wide': ([0, 1.43, 0.238], [0, 1.1, -0.6], 90)}
    for Y in (-150, -40):
        for n, (cp, cl, f) in VMC.items(): V.append((f'vm_{n}_Y{Y}', {'mode': 'pov', 'X': round(PX(Y), 2), 'Y': Y, 'vmcam': {'p': cp, 'l': cl, 'fov': f}}))
    for ph in (-0.35, 0.35):
        for Y in (-120, -40): V.append((f'vm_lean{ph}_Y{Y}', {'mode': 'pov', 'X': round(PX(Y), 2), 'Y': Y, 'phi': ph}))
if which in ('rear', 'all'):
    for Y in range(-170, 30, 10): V.append((f'rear_Y{Y}', {'mode': 'free', 'X': PX(Y), 'Y': Y, 'player': False, 'p': [PX(Y), 1.42, -Y], 'l': [PX(Y), 1.42 - 0.02 * 30, -Y + 30], 'fov': 44, 'near': 0.5}))
if which in ('chase', 'all'):
    for Y in range(-170, 30, 10): V.append((f'chase_Y{Y}', {'mode': 'free', 'X': PX(Y), 'Y': Y, 'player': True, 'p': [PX(Y) + 3.0, 3.4, -Y + 6.4], 'l': [PX(Y), 0.8, -Y], 'fov': 72}))
if which in ('clip', 'all'):
    for z in [11.5, 9, 7, 3, 0, -3, -5.5, -9, -12, -14.5, -16]:
        V.append((f'clip_z{z}', {'mode': 'free', 'X': 1.5, 'Y': -5, 'player': True, 'p': [4.5, 3.4, z], 'l': [2.0, 0.8, min(z - 6, 4)], 'fov': 72}))
    V.append(('clipC_start', {'mode': 'free', 'X': 1.5, 'Y': -5, 'player': True, 'p': [19, 3.2, -10], 'l': [1.5, 0.8, 5], 'fov': 26}))
    V.append(('clipC_start_w', {'mode': 'free', 'X': 1.5, 'Y': -5, 'player': True, 'p': [19, 3.2, -10], 'l': [1.5, 0.8, 5], 'fov': 50}))
    V.append(('clipC_follow', {'mode': 'free', 'X': 8, 'Y': 14, 'player': True, 'p': [10.5, 3.4, -16.5], 'l': [8, 0.8, -14], 'fov': 58}))
if which in ('wide', 'all'):
    WS = {'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)), 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
     'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)), 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
     'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)), 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
     'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)), 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
     'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)), 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
     'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)), 'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
     'x_far150_air': ((-2.0, -150.0, 25.0), (6.0, 0.0, 0.0)), 'x_junction_top': ((8.0, -5.0, 70.0), (8.0, 8.0, 0.0)),
     'x_lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)), 'x_under_deck_up': ((8.0, -60.0, 1.6), (8.5, -50.0, 8.0)),
     'x_under_deck_uturn': ((6.0, 18.0, 1.6), (12.0, 30.0, 6.0)), 'x_west_soi': ((-6.0, -2.0, 2.0), (-60.0, -2.0, 2.0)),
     'x_east_far': ((24.0, 0.0, 2.0), (90.0, 0.0, 2.0)), 'x_footpath_r_-60': ((3.6, -62.0, 1.4), (3.6, -40.0, 0.3)),
     'x_footpath_l_-60': ((-6.8, -62.0, 1.4), (-7.5, -40.0, 0.3)), 'x_police_front': ((2.0, 22.0, 1.6), (9.0, 33.0, 1.6)),
     'x_under_deck_mid': ((0.0, -40.0, 1.5), (1.0, 0.0, 5.0)), 'x_parked_under_bridge': ((2.0, -75.0, 1.5), (9.0, -50.0, 0.8)),
     'x_shops_left_-60': ((0.0, -70.0, 1.6), (-10.0, -55.0, 2.0)), 'x_shops_left_-120': ((0.0, -130.0, 1.6), (-10.0, -115.0, 2.0)),
     'x_shops_right_-150': ((4.0, -160.0, 1.6), (14.0, -145.0, 2.0)), 'x_median_-100': ((2.6, -110.0, 1.4), (4.5, -95.0, 0.2)),
     'x_road_far_-172': ((2.6, -172.0, 1.42), (2.6, 30.0, 0.0)), 'x_air_back': ((10.0, 60.0, 30.0), (0.0, -60.0, 0.0))}
    vf = 2 * math.degrees(math.atan(math.tan(math.radians(45)) * 720 / 1280))
    for n, ((px, py, pz), (lx, ly, lz)) in WS.items():
        V.append((f'wide_{n}', {'mode': 'free', 'X': 2.6, 'Y': max(-172, min(25, py)), 'player': False, 'p': [px, pz, -py], 'l': [lx, lz, -ly], 'fov': vf}))
PARTS = r'''(()=>{ const g=__game; const T=window.__THREE; g.setRiderVisible(true); g.pos.X=2.6; g.pos.Y=-150; g.heading=0; g.phi=0; g.v=0; g.syncPlayer(); g.player.updateMatrixWorld(true);
  const cen=(o)=>{ const v=new T.Vector3(), s=new T.Vector3(); let n=0; o.traverse(m=>{ if(!m.isMesh) return; const P=m.geometry.attributes.position; const st=Math.max(1,Math.floor(P.count/400)); for(let i=0;i<P.count;i+=st){ if(m.isSkinnedMesh) m.getVertexPosition(i,v); else v.fromBufferAttribute(P,i); v.applyMatrix4(m.matrixWorld); s.add(v); n++; } }); return s.divideScalar(n).toArray().map(x=>+x.toFixed(3)); };
  const out={}; g.player.traverse(o=>{ if(o.name==='helmet' && !out.helmet) out.helmet=cen(o); if(o.name==='mirror_glass_L') out.mirL=cen(o); if(o.name==='mirror_glass_R') out.mirR=cen(o); if(o.name==='gauge_face') out.gauge=cen(o); });
  let gl=null; g.player.traverse(o=>{ if(o.name==='Body_2') gl=o; });
  if(gl){ const v=new T.Vector3(); const P=gl.geometry.attributes.position; const L=[],R=[]; for(let i=0;i<P.count;i+=3){ gl.getVertexPosition(i,v); v.applyMatrix4(gl.matrixWorld); (v.x<g.player.position.x?L:R).push(v.clone()); }
    const av=(A)=>{ const s=new T.Vector3(); A.forEach(a=>s.add(a)); return s.divideScalar(Math.max(1,A.length)).toArray().map(x=>+x.toFixed(3)); }; out.gloveL=av(L); out.gloveR=av(R); }
  const fp=g.player.position; out.footL=[fp.x-0.35, 0.1, fp.z+0.1]; out.whole=[fp.x, 0.7, fp.z];
  return out; })()'''
async def go(p):
    t = await opengame(p)
    if which in ('plr', 'all'):
        parts = await t.ev(PARTS)
        print('PARTS', json.dumps(parts), flush=True)
        PLAN = {'whole': ((1.8, 3.2), range(8)), 'helmet': ((0.7,), range(8)), 'gloveL': ((0.7,), (0, 7, 6, 5)), 'gloveR': ((0.7,), (0, 1, 2, 3)),
                'mirL': ((0.7,), (0, 7, 4)), 'mirR': ((0.7,), (0, 1, 4)), 'gauge': ((0.7,), (0, 4, 3)), 'footL': ((1.2,), (6, 5, 7))}
        for pn, c in parts.items():
            dists, angs = PLAN.get(pn, ((0.7,), range(8)))
            for dist in dists:
                for k in angs:
                    a = k * math.pi / 4
                    V.append((f'plr_{pn}_d{dist}_a{k*45}', {'mode': 'free', 'X': 2.6, 'Y': -150, 'player': True, 'p': [c[0] + math.sin(a) * dist, c[1] + (0.35 if k % 2 else 0.1), c[2] + math.cos(a) * dist], 'l': c, 'fov': 45}))
    # ตรวจความนิ่งของการเรนเดอร์ (LEQUAL 2 ครั้งในคำสั่งเดียว)
    ctl = await t.ev("""(()=>{ const g=__game; const gl=g.renderer.getContext(); const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight; const a=new Uint8Array(W*H*4), b=new Uint8Array(W*H*4);
       g.mirrorFrame=0; g.render(); gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,a); g.mirrorFrame=0; g.render(); gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,b);
       let c=0; for(let i=0;i<a.length;i+=4) if(Math.abs(a[i]-b[i])>6||Math.abs(a[i+1]-b[i+1])>6||Math.abs(a[i+2]-b[i+2])>6) c++; return c; })()""")
    print('CONTROL LEQUAL vs LEQUAL diff px =', ctl, flush=True)
    have = {json.loads(l)['name'] for l in open(LOG)} if os.path.exists(LOG) else set()
    done=0; MAXV=int(os.environ.get('MAXV','20'))
    for name, v in V:
        if name in have: continue
        if done>=MAXV: break
        done+=1
        try:
            r = await t.ev("([v,w])=>window.__tieView(v,w)", [v, True])
        except Exception as e:
            print('ERR', name, e, flush=True); break
        save_url(r['img'], f'{O}/{name}.jpg')
        if r['mask']: save_url(r['mask'], f'{O}/{name}_mask.png')
        rec = {'name': name, 'view': v, 'cnt': r['cnt'], 'ms': r['ms'], 'cam': r['cam'], 'ctl': ctl}
        open(LOG, 'a').write(json.dumps(rec) + '\n'); print(name, r['cnt'], r['ms'], flush=True)
    await t.close()
run(go)
