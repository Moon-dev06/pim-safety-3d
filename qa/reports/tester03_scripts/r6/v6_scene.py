# tester03 r6 — ภาพฉาก: หน้าตึก (ใกล้/กลาง/ไกล ทั้งสองฝั่ง), แสงเรือง (เปิด/ปิด, เฉียง, หลังกำแพง, ผ่านต้นไม้), lightmap, sv_* มุมเดิม
# พิกัดในรายการ = เกม (X, Y, สูง) -> three (X, สูง, -Y) ; 1280x720 ; T03IMG/scene6/
from t03lib import *
import math
D = f'{IMG}/scene6'
G = lambda a: [a[0], a[2], -a[1]]
V = {}
SV = {'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)), 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
 'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)), 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
 'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)), 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
 'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)), 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
 'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)), 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)), 'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
 'x_far150_air': ((-2.0, -150.0, 25.0), (6.0, 0.0, 0.0)), 'x_air_back': ((10.0, 60.0, 30.0), (0.0, -60.0, 0.0)),
 'x_lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)), 'x_under_deck_mid': ((0.0, -40.0, 1.5), (1.0, 0.0, 5.0)),
 'x_end_north': ((0.0, 120.0, 2.0), (0.0, 200.0, 2.0)), 'x_end_south': ((-2.0, -195.0, 2.0), (-2.0, -260.0, 2.0)),
 'x_warehouse_lot': ((-6.5, -18.0, 2.0), (-30.0, -2.0, 1.0)), 'x_uturn_pier_r': ((10.0, 16.0, 1.6), (17.0, 32.0, 3.0))}
for k, v in SV.items(): V[k] = (v[0], v[1], 90)
# หน้าตึก: ทั้งสองฝั่ง กล้องกลางถนนสูงตาคน มองเฉียง 35° ไปข้างหน้า และใกล้ 4 ม. (ความละเอียด) และไกล 80 ม.
for Y in (-250, -170, -120, -60, 40, 100, 170, 250):
    for side, sx, wx in (('L', -1.5, -12.0), ('R', 13.0, 30.0)):
        V[f'fac_{side}_Y{Y}_mid'] = ((sx, Y, 1.6), (wx, Y + 12, 4.0), 70)
        V[f'fac_{side}_Y{Y}_near'] = ((wx + (3.5 if side == 'L' else -3.5), Y, 1.7), (wx, Y + 2, 2.6), 60)
        V[f'fac_{side}_Y{Y}_far'] = ((sx, Y - 40, 1.6), (wx, Y + 40, 4.0), 40)
# แสงเรือง: เลือกดวงตัวแทนจาก manifest
M = json.load(open('/home/claude/pim-3d/dist-real/level1/manifest.json'))
pick = {}
for l in M['lights']:
    k = l['type']
    if k == 'street_lamp': continue
    pick.setdefault(k, [])
    if len(pick[k]) < (3 if k == 'shop_tube' else 2): pick[k].append(l)
GL = []
for k, ls in pick.items():
    for i, l in enumerate(ls):
        P = (l['x'], l['y'], l['z']); n = l['n']; nx, ny = n[0], n[1]
        if abs(nx) + abs(ny) < 0.1: nx, ny = (-1.0 if l['x'] > 10 else 1.0), 0.0   # หันลง: มองจากฝั่งถนน
        tx, ty = -ny, nx
        base = f'glow_{k}{i}'
        GL += [(base + '_front6', (P[0] + nx * 6, P[1] + ny * 6, 1.6), P, 50),
               (base + '_oblique', (P[0] + nx * 2.0 + tx * 3.5, P[1] + ny * 2.0 + ty * 3.5, P[2] - 0.6), P, 50),
               (base + '_graze', (P[0] + nx * 0.6 + tx * 5, P[1] + ny * 0.6 + ty * 5, P[2]), P, 40),
               (base + '_behind', (P[0] - nx * 4, P[1] - ny * 4, P[2] + 0.5), P, 60),
               (base + '_far30', (P[0] + nx * 22 + tx * 18, P[1] + ny * 22 + ty * 18, 1.6), P, 40)]
for n, p, l, f in GL: V[n] = (p, l, f)
async def go(p):
    t = T(p, query='startY=-30', vw=1280, vh=720)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI); await t.hud(False)
    info = await t.ev("(()=>{const g=__game; let grp=null; g.scene.traverse(o=>{ if(o.name==='light_glows') grp=o; }); window.__glows=grp; return grp? grp.children.length : -1})()")
    print('glows', info, flush=True)
    vf = 2 * math.degrees(math.atan(math.tan(math.radians(45)) * 720 / 1280))
    for n, (pp, ll, f) in V.items():
        if os.path.exists(f'{D}/{n}.jpg') and (not n.startswith('glow_') or os.path.exists(f'{D}/{n}_OFF.jpg')): continue
        fov = vf if f == 90 else f
        await t.ev(f"(()=>{{const g=__game; g.pos.X={pp[0]}; g.pos.Y={max(-195, min(140, pp[1]))}; g.syncPlayer(); return 1}})()")
        a, b = G(pp), G(ll)
        try:
            url = await t.ev(f"window.__grab({a[0]},{a[1]},{a[2]},{b[0]},{b[1]},{b[2]},{fov},false)")
            save_url(url, f'{D}/{n}.jpg')
            from PIL import Image as _I; import numpy as _np
            if _np.asarray(_I.open(f'{D}/{n}.jpg').convert('L')).mean() < 3: os.remove(f'{D}/{n}.jpg'); raise Exception('black')
            if n.startswith('glow_'):
                await t.ev("window.__glows.visible=false")
                url = await t.ev(f"window.__grab({a[0]},{a[1]},{a[2]},{b[0]},{b[1]},{b[2]},{fov},false)")
                save_url(url, f'{D}/{n}_OFF.jpg'); await t.ev("window.__glows.visible=true")
            print('shot', n, flush=True)
        except Exception as e:
            print('ERR', n, e, flush=True); break
    print('errs', t.errs[:5], [c for c in t.cons if 'GL Driver' not in c][:10]); await t.close()
run(go)
