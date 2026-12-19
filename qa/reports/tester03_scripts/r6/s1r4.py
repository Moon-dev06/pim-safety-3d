# tester03 r1 — session หลัก: ขี่จริงจากจุดเริ่ม ถ่ายทุก 2 ม. (POV+HUD และกล้องไล่หลัง) -> หยุด -> UI ทุกสถานะ
# -> คลิป B, C (ผิด), A (ถูก), การ์ด, ขับผ่านปลอดภัย ทุก 0.25 วิ 4 มุม (เกม / บน / ข้าง / ระดับพื้นที่จุดชน)
# ใช้: python3 s1_main.py W H tag [clips]
from t03lib import *
W, H, TAG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
CLIPS = len(sys.argv) > 4 and sys.argv[4] in ('clips', 'clipA')
ONLYA = len(sys.argv) > 4 and sys.argv[4] == 'clipA'
MOB = TAG.startswith('phone')
FL = os.environ.get('FL') == '1'
D = f'{IMG}/{TAG}'
LOG = open(f'/home/claude/pim-3d/qa/reports/tester03_scripts/r6/log_r6_{TAG}' + os.environ.get('SEGY', '') + '.jsonl', 'w')
def log(**k):
    LOG.write(json.dumps(k, ensure_ascii=False) + '\n'); LOG.flush()

PAIRS = r"""(() => { const g = __game; const objs = [['player', g.player]];
  for (const [k, a] of Object.entries(g.actors)) if (a.visible) objs.push([k, a]);
  (g.npcs || []).forEach((n, i) => { if (!n.actor) objs.push(['npc' + i, n.obj]); });
  const out = []; for (let i = 0; i < objs.length; i++) for (let j = i + 1; j < objs.length; j++) {
    const a = objs[i][1], b = objs[j][1]; if (a.position.distanceTo(b.position) > 7) continue;
    out.push([objs[i][0], objs[j][0], +window.__vgap(a, b).toFixed(3)]); } return out; })()"""

UISTATE = r"""(() => { const t = id => { const e = document.getElementById(id); return e ? {h: e.hidden || getComputedStyle(e).display === 'none' || getComputedStyle(e).visibility === 'hidden', x: (e.innerText || '').trim().slice(0, 200)} : null };
  return {st: __game.state, nav: t('nav'), warn: t('warning'), hint: t('hint'), cap: t('caption'), modal: t('modal'), ask: t('ask'), lesson: t('lesson'), timer: t('timer'), spd: (document.querySelector('#speed, .speed, [class*=speed]') || {}).innerText}; })()"""


# ก้าวเวลาทีละเฟรมพร้อมอัปเดตกล้องเกมทุกเฟรม (กล้องคลิปใช้ lerp ตาม dt)
STEPC = "((n) => { const g = __game; for (let k = 0; k < n; k++) { window.__upd(1/60); if (g.state === 'anim') g.updateCamera(1/60); } return g.state; })"


async def ui_shot(t, name):
    p = await gshot(t, f'{D}/ui/{name}.png')
    log(ph='ui', name=name, ui=await t.ev(UISTATE))
    return p


async def clip(t, kind, other):
    """ถ่ายคลิปจนจบ (state ออกจาก anim)"""
    k = 0
    s = await t.ev("__game.stopPos")
    while True:
        st = await t.ev("__game.state")
        if st != 'anim' or k > 80:
            break
        P = await t.ev(f"(()=>{{const g=__game; const p=g.player.position, o=g.actors['{other}'].position; return [p.x,p.y,p.z,o.x,o.y,o.z]}})()")
        mx, mz = (P[0] + P[3]) / 2, (P[2] + P[5]) / 2
        # กล้องระดับพื้นที่จุดกึ่งกลางระหว่างรถเรากับคู่กรณี มองจากซ้าย-หลัง
        views = [{'game': True},
                 {'p': [s['X'] + 1.5, 24, -(s['Y'] + 9)], 'l': [s['X'] + 1.5, 0, -(s['Y'] + 9.6)], 'fov': 58},
                 {'p': [-6.8, 1.1, -(s['Y'] + 8)], 'l': [6, 0.5, -(s['Y'] + 8)], 'fov': 72},
                 {'p': [mx - 3.2, 0.35, mz + 3.2], 'l': [mx, 0.35, mz], 'fov': 55}]
        tt = f'{k * 0.25:05.2f}'
        await t.ev("window.__rgame(0)")
        await multi(t, views, 2, 2, [f'{D}/clip_{kind}/game_{tt}.jpg', f'{D}/clip_{kind}/top_{tt}.jpg', f'{D}/clip_{kind}/side_{tt}.jpg', f'{D}/clip_{kind}/low_{tt}.jpg'])
        if k % 4 == 0:
            await gshot(t, f'{D}/clip_{kind}/hud_{tt}.jpg', jpeg=True)
        mins = await t.miny(); pairs = await t.ev(PAIRS)
        log(ph='clip', kind=kind, t=k * 0.25, ui=(await t.ev("(()=>{const e=document.getElementById('caption');return e?e.innerText:''})()")),
            miny=[(m['name'], m['minY']) for m in mins], pairs=pairs,
            wheel=await t.ev("(()=>{const g=__game;let r=null;g.actors['" + other + "'].traverse(o=>{if(!r&&/wheel|tire|tyre|rim/i.test(o.name))r=[o.name,+o.rotation.x.toFixed(3)]});return r})()"))
        await t.ev(STEPC, 15)
        k += 1
    log(ph='clipend', kind=kind, frames=k, st=await t.ev("__game.state"))


FADES = 0
async def fade_capture(t):
    global FADES
    FADES += 1
    P0 = await t.ev("(()=>{const g=__game;return [g.pos.X,g.pos.Y,g.heading]})()")
    log(ph='fade_start', pos=P0)
    async def fshot(name, op):
        await t.ev(f"(()=>{{const e=document.getElementById('fadecut'); e.style.transition='none'; e.style.opacity='{op}'; return 1}})()")
        await gshot(t, f'{D}/fade{FADES}/{name}.png')
    await fshot('0_before_op0', 0); await fshot('1_op0.5', 0.5); await fshot('2_op1', 1)
    n = await t.ev("window.__release(380)")
    P1 = await t.ev("(()=>{const g=__game;return [g.pos.X,g.pos.Y,g.heading, g.state]})()")
    log(ph='fade_jump', released=n, pos=P1)
    await fshot('3_after_jump_op1', 1); await fshot('4_after_jump_op0.5', 0.5)
    await t.ev("window.__release(120)")
    await fshot('5_after_op0', 0)
    await t.ev("(()=>{const e=document.getElementById('fadecut'); e.style.transition='opacity .35s'; return 1})()")

async def go(p):
    t = T(p, query=('startY=' + os.environ['SEGY']) if os.environ.get('SEGY') else '', vw=W, vh=H, mobile=MOB)
    await t.open()
    await t.ev(NOLOOP); await t.ev(MULTI)
    log(ph='open', load=t.loadT, pos=await t.ev("__game.pos"))
    if FL:
        await t.ev("(()=>{const g=__game; g.pos.X=-5.5; g.syncPlayer(); return 1})()")
    await ui_shot(t, '01_drive_start')
    # ---------- ขี่ ----------
    fast = MOB  # มือถือ: เร่งเกิน 60 แล้วเบรกช้า เลยเส้น -> ถอย
    nextY = float(os.environ.get('SEGY', '-170')); n = int(os.environ.get('SEGN', '0')); r = None; ENDY = float(os.environ.get('ENDY', '99'))
    ctl0 = ("(g)=>{const Y=g.pos.Y; if(Y>=NEXTY) return false; const tv=%s; g.input.btn.accel=g.v<tv?1:0; g.input.btn.brake=(Y>%s)?1:0;"
            " const tx = Y<-85?-1.6:(Y<-40?-1.6+(Y+85)/45*3.1:1.5); if(g.state==='drive'){ if(!%s) g.pos.X+= (tx-g.pos.X)*0.05; g.heading=0; g.phi=0;} }") % (
        '18' if fast else '8.4', '-3' if fast else '-9', 'true' if fast else 'false')
    while n < 170:
        st = await t.ev("__game.state")
        if st in ('drive', 'fallen'):
            r = await t.ev(STEP, [900, ctl0.replace('NEXTY', str(nextY)), ['question', 'creep', 'backup', 'repos']])
        elif st in ('creep', 'backup'):
            r = await t.ev(STEP, [15, None, ['question', 'repos']])
        elif st == 'repos':
            await fade_capture(t)
            r = await t.ev(STEP, [1, None, None])
        else:
            break
        st = r['state']
        if st == 'repos':
            await fade_capture(t); r = await t.ev(STEP, [1, None, None]); st = r['state']
        if st in ('question', 'choose'):
            break
        if r['Y'] > ENDY:
            log(ph='segend', r=r); LOG.close(); await t.close(); return
        cl = await t.ev("window.__ctxlost || 0")
        if cl: log(ph='CTXLOST', n=n, Y=r['Y'])
        tag = f'{n:03d}_Y{r["Y"]:+07.1f}_{st}' + ('_CTXLOST' if cl else '')
        await gshot(t, f'{D}/ride_pov/{tag}.jpg', jpeg=True)
        if n < 3 or (r['Y'] > -128 and not getattr(t, '_hr', False)):
            log(ph='hint', n=n, Y=r['Y'], hint=await t.ev("(()=>{const e=document.getElementById('hint');const b=e.getBoundingClientRect();return [e.hidden,e.style.opacity,e.innerText,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]})()"))
        if r['Y'] > -128 and not getattr(t, '_hr', False):
            t._hr = True; await t.ev("window.__release && (window.__release(6000), window.__release(6700))")
        if os.environ.get('NOCHASE') == '1' and st == 'drive' and r['Y'] < -40:
            log(ph='ride', n=n, r=r, ui=await t.ev(UISTATE)); n += 1; nextY = r['Y'] + 2; continue
        await t.ev("window.__release && window.__release(1200)")
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z]})()")
        if st in ('creep', 'backup'):
            await multi(t, [{'p': [P[0] - 1.4, P[1] + 2.0, P[2] + 4.6], 'l': [P[0] + 0.2, P[1] + 0.7, P[2] - 3], 'fov': 66},
                            {'p': [P[0] + 2.8, P[1] + 1.6, P[2] - 4.5], 'l': [P[0], P[1] + 0.8, P[2]], 'fov': 50},
                            {'p': [P[0] + 0.01, 14, P[2] - 1.0], 'l': [P[0], 0, P[2] - 1.2], 'fov': 70},
                            {'p': [P[0] - 4.5, 0.45, P[2] - 1.0], 'l': [P[0] + 2, 0.4, P[2] - 1.0], 'fov': 70}], 2, 2,
                        [f'{D}/ride_chase/{tag}.jpg', f'{D}/ride_front/{tag}.jpg', f'{D}/ride_top/{tag}.jpg', f'{D}/ride_low/{tag}.jpg'])
        elif r['Y'] > -40 or n % 3 == 0:
            await multi(t, [{'p': [P[0] - 1.4, P[1] + 2.0, P[2] + 4.6], 'l': [P[0] + 0.2, P[1] + 0.7, P[2] - 3], 'fov': 66},
                        {'p': [P[0] + 2.8, P[1] + 1.6, P[2] - 4.5], 'l': [P[0], P[1] + 0.8, P[2]], 'fov': 50}], 2, 1,
                    [f'{D}/ride_chase/{tag}.jpg', f'{D}/ride_front/{tag}.jpg'])
        mins, pairs = [], []
        if r['Y'] > -40 or n % 3 == 0 or st != 'drive':
            mins = await t.miny(); pairs = await t.ev(PAIRS)
        log(ph='ride', n=n, r=r, miny=[(m['name'], m['minY'], m['X'], m['Y']) for m in mins], pairs=pairs, ui=await t.ev(UISTATE))
        if r['v'] > 60.5 and not getattr(t, '_os', False):
            t._os = True; await t.ev(STEP, [100, None, None]); await ui_shot(t, '02_overspeed'); await t.ev("window.__release(1200)")
        n += 1
        nextY = r['Y'] + 2
    log(ph='rideend', r=r)
    await t.pg.wait_for_timeout(500)
    await ui_shot(t, '03_question')
    await t.ev("window.__release(2800)")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=30000)
    log(ph='stopPos', sp=await t.ev("__game.stopPos"))
    await t.ev("window.__rgame(0)")
    await ui_shot(t, '04_choose_t5')
    await t.ev(STEP, [150, None, None]); await ui_shot(t, '05_choose_t2.5')
    await t.ev(STEP, [160, None, None]); await ui_shot(t, '06_timeout_modal')
    await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(400)
    await ui_shot(t, '07_choose_after_timeout')
    if not CLIPS:
        LOG.close(); print('errs', t.errs[:5]); await t.close(); return
    seq = [('B', 'motoLeft'), ('C', 'carOpposite'), ('A', 'carLeft')]
    if ONLYA: seq = [('A', 'carLeft')]
    for kind, other in seq:
        await t.ev(f"__game.onChoose('{kind}')")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=20000)
        await clip(t, kind, other)
        await t.pg.wait_for_timeout(600)
        if kind != 'A':
            await ui_shot(t, f'10_popup_{kind}')
            await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(500)
            await ui_shot(t, f'11_choose_after_{kind}')
    await ui_shot(t, '20_lesson')
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_function("__game.state==='anim'", timeout=20000)
    await clip(t, 'safe', 'carLeft')
    await t.pg.wait_for_timeout(800)
    await ui_shot(t, '30_complete')
    log(ph='done', errs=t.errs[:10], cons=[c for c in t.cons if 'GL Driver' not in c][:20])
    LOG.close(); print('errs', t.errs[:5]); await t.close()

run(go)
