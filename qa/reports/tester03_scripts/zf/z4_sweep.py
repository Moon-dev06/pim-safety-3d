# tester03 zfight r1 — กวาดทั้งเส้นทาง: POV ทุก 2 ม., กระจกหลัง(เต็มจอ), กล้องไล่หลัง, กล้องคลิป, มุมกว้าง
from ztie import *
import math
O = '/home/claude/pim-3d/qa/reports/img/tester03_zfight_r1/sweep'
LOG = '/home/claude/pim-3d/qa/reports/tester03_scripts/zf/sweep.jsonl'
which = sys.argv[1]
V = []
def PX(Y):  # เส้นทางขี่จริง: เริ่ม X −1.6 (START_X) -> จอดที่เส้น X ~1.5 -> เลี้ยวเข้าช่องกลับรถ
    if Y <= -100: return -1.6
    if Y <= -5: return -1.6 + (1.5 + 1.6) * (Y + 100) / 95
    if Y <= 12: return 1.5 + (Y + 5) * 0.08
    return 2.9 + (Y - 12) * 0.25
if which in ('pov', 'all'):
    for Y in range(-172, 28, 2): V.append((f'pov_Y{Y}', {'mode': 'pov', 'X': round(PX(Y), 2), 'Y': Y}))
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
async def go(p):
    t = await opengame(p)
    # ตรวจความนิ่งของการเรนเดอร์ (LEQUAL 2 ครั้งในคำสั่งเดียว)
    ctl = await t.ev("""(()=>{ const g=__game; const gl=g.renderer.getContext(); const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight; const a=new Uint8Array(W*H*4), b=new Uint8Array(W*H*4);
       g.mirrorFrame=0; g.render(); gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,a); g.mirrorFrame=0; g.render(); gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,b);
       let c=0; for(let i=0;i<a.length;i+=4) if(Math.abs(a[i]-b[i])>6||Math.abs(a[i+1]-b[i+1])>6||Math.abs(a[i+2]-b[i+2])>6) c++; return c; })()""")
    print('CONTROL LEQUAL vs LEQUAL diff px =', ctl, flush=True)
    have = {json.loads(l)['name'] for l in open(LOG)} if os.path.exists(LOG) else set()
    for name, v in V:
        if name in have: continue
        try:
            r = await t.ev("([v,w])=>window.__tieView(v,w)", [v, True])
        except Exception as e:
            print('ERR', name, e, flush=True); continue
        save_url(r['img'], f'{O}/{name}.jpg')
        if r['mask']: save_url(r['mask'], f'{O}/{name}_mask.png')
        rec = {'name': name, 'view': v, 'cnt': r['cnt'], 'ms': r['ms'], 'cam': r['cam'], 'ctl': ctl}
        open(LOG, 'a').write(json.dumps(rec) + '\n'); print(name, r['cnt'], r['ms'], flush=True)
    await t.close()
run(go)
