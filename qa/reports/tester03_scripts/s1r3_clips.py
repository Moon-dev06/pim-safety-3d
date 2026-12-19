# tester03 r1 — session หลัก: ขี่จริงจากจุดเริ่ม ถ่ายทุก 2 ม. (POV+HUD และกล้องไล่หลัง) -> หยุด -> UI ทุกสถานะ
# -> คลิป B, C (ผิด), A (ถูก), การ์ด, ขับผ่านปลอดภัย ทุก 0.25 วิ 4 มุม (เกม / บน / ข้าง / ระดับพื้นที่จุดชน)
# ใช้: python3 s1_main.py W H tag [clips]
from t03lib import *
W, H, TAG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
CLIPS = len(sys.argv) > 4 and sys.argv[4] in ('clips', 'clipA')
ONLYA = len(sys.argv) > 4 and sys.argv[4] == 'clipA'
MOB = W < 1000
D = f'{IMG}/{TAG}'
LOG = open(f'/home/claude/pim-3d/qa/reports/tester03_scripts/log_r3_clips_{TAG}.jsonl', 'w')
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
    DT = 0.25 if kind == 'C' else 0.5
    while True:
        st = await t.ev("__game.state")
        if st != 'anim' or k > 90:
            break
        P = await t.ev(f"(()=>{{const g=__game; const p=g.player.position, o=g.actors['{other}'].position; return [p.x,p.y,p.z,o.x,o.y,o.z]}})()")
        mx, mz = (P[0] + P[3]) / 2, (P[2] + P[5]) / 2
        # กล้องระดับพื้นที่จุดกึ่งกลางระหว่างรถเรากับคู่กรณี มองจากซ้าย-หลัง
        views = [{'game': True},
                 {'p': [s['X'] + 0.5, 7.6, -(s['Y'] + 8)], 'l': [s['X'] + 0.5, 0, -(s['Y'] + 8.3)], 'fov': 100},
                 {'p': [4.3, 1.0, -(s['Y'] + 7)], 'l': [-4, 0.5, -(s['Y'] + 7)], 'fov': 80},
                 {'p': [mx + 0.6, 0.35, mz + 4.8], 'l': [mx, 0.3, mz], 'fov': 55}]
        tt = f'{k * DT:05.2f}'
        await t.ev("window.__rgame(0)")
        await multi(t, views, 2, 2, [f'{D}/clip_{kind}/game_{tt}.jpg', f'{D}/clip_{kind}/top_{tt}.jpg', f'{D}/clip_{kind}/side_{tt}.jpg', f'{D}/clip_{kind}/low_{tt}.jpg'])
        if k % (4 if DT < 0.3 else 2) == 0:
            await gshot(t, f'{D}/clip_{kind}/hud_{tt}.jpg', jpeg=True)
        mins = await t.miny(); pairs = await t.ev(PAIRS)
        log(ph='clip', kind=kind, t=k * DT, ui=(await t.ev("(()=>{const e=document.getElementById('caption');return e?e.innerText:''})()")),
            miny=[(m['name'], m['minY']) for m in mins], pairs=pairs,
            wheel=await t.ev("(()=>{const g=__game;let r=null;g.actors['" + other + "'].traverse(o=>{if(!r&&/wheel|tire|tyre|rim/i.test(o.name))r=[o.name,+o.rotation.x.toFixed(3)]});return r})()"))
        await t.ev(STEPC, int(60 * DT))
        k += 1
    log(ph='clipend', kind=kind, frames=k, st=await t.ev("__game.state"))



async def go(p):
    t = T(p, query='startY=-40', vw=W, vh=H, mobile=MOB)
    await t.open()
    await t.ev(NOLOOP); await t.ev(MULTI)
    SX = float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
    BR = float(sys.argv[5]) if len(sys.argv) > 5 else -9
    r = await t.ev(STEP, [60 * 40, f"(g)=>{{ if(g.state==='drive'){{ g.pos.X += ({SX}-g.pos.X)*0.05; g.heading=0; g.phi=0; g.input.btn.accel = (g.v<7 && g.pos.Y<{BR})?1:0; g.input.btn.brake = g.pos.Y>{BR}?1:0; }} }}", ['question']])
    await t.ev("window.__release(2800)")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    await t.ev("window.__rgame(0)")
    await gshot(t, f'{D}/ui/00_choose_natural.png')
    log(ph='stop', r=r, sp=await t.ev("__game.stopPos"))
    for kind, other in [('B', 'motoLeft'), ('C', 'carOpposite'), ('A', 'carLeft')]:
        await t.ev(f"__game.onChoose('{kind}')")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=20000)
        await clip(t, kind, other)
        await t.pg.wait_for_timeout(1200)
        if kind != 'A':
            await ui_shot(t, f'10_popup_{kind}')
            await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(1200)
            await ui_shot(t, f'11_choose_after_{kind}')
    await t.pg.wait_for_timeout(1500)
    await ui_shot(t, '20_lesson')
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_function("__game.state==='anim'", timeout=20000)
    await clip(t, 'safe', 'carLeft')
    await t.pg.wait_for_timeout(1500)
    await ui_shot(t, '30_complete')
    log(ph='done', errs=t.errs[:10], cons=[c for c in t.cons if 'GL Driver' not in c][:20])
    LOG.close(); print('errs', t.errs[:5]); await t.close()

run(go)
