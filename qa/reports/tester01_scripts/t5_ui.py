# รอบ 5: ข้อความบนจอ (รถล้มใหม่ + ข้อความเตือนอื่น) ตัดบรรทัดตรงไหน ทั้ง 1280x720 และมือถือ 844x390 (จอสัมผัส)
#   + มือถือ: ปุ่มบนจอ, คำแนะนำทับแถบทรงตัว, ป้าย PIM vs หน้าปัด, วง A/B/C, กรอบกด, กระจกซ่อน ; หมดเวลา -> ตกลง -> ตัวจับเวลา (R-31)
import sys
from t5lib import *
from t5_nat import CIRC
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.syncPlayer(); g.startDrive(); return g.state; })"""
# ตำแหน่งตัดบรรทัด: ไล่ตัวอักษรใน text node ดู top ของแต่ละตัว
LINES = r"""((id) => { const e = document.getElementById(id); if (!e || e.hidden) return null; const tn = [...e.childNodes].find(n => n.nodeType === 3); const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
  const out = {text: e.innerText, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], font: cs.fontSize, family: cs.fontFamily.slice(0, 40), lines: []};
  if (!tn) return out; const rg = document.createRange(); let cur = '', top = null;
  for (let i = 0; i < tn.length; i++) { rg.setStart(tn, i); rg.setEnd(tn, i + 1); const rs = rg.getClientRects(); if (!rs.length) { cur += tn.data[i]; continue; } const t = Math.round(rs[0].top);
    if (top !== null && Math.abs(t - top) > 4) { out.lines.push(cur); cur = ''; } top = t; cur += tn.data[i]; }
  out.lines.push(cur); out.inView = r.x >= 0 && r.right <= innerWidth && r.y >= 0 && r.bottom <= innerHeight; return out; })"""
R = """((ids)=>ids.map(id=>{const e=document.getElementById(id); if(!e) return [id,null]; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
  return [id, {vis: !(e.hidden||cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0), x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height), text:(e.innerText||'').trim().slice(0,60)}]}))"""
def inter(a, b):
    return max(0, min(a['x']+a['w'], b['x']+b['w']) - max(a['x'], b['x'])) * max(0, min(a['y']+a['h'], b['y']+b['h']) - max(a['y'], b['y']))
async def go(p):
    mob = 'mobile' in sys.argv
    vw, vh = (844, 390) if mob else (1280, 720); sfx = '_m' if mob else ''
    t = T(p, 'startY=-60', vw, vh)
    if mob: t.ctxopt = {'has_touch': True, 'is_mobile': True, 'device_scale_factor': 1}
    await t.open(); await t.ev(GEOM); await t.ev(VGEOM)
    print('touch', await t.ev("__game.touch"), 'font', await t.ev("document.fonts.check('16px Prompt')"), flush=True)
    await t.start(wait_drive=False)
    await t.pg.wait_for_function("__game.state==='drive'", timeout=120000)
    await t.ev(FREEZE)
    ids = ['hint', 'leanMeter', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'nav', 'warning', 'speedVal', 'limitSign', 'touch']
    rs = dict(await t.ev(R, ids)); print('RECTS drive', J(rs), flush=True)
    for k in ['btnLeft', 'btnRight', 'btnAccel', 'btnBrake']:
        if rs.get(k) and rs[k]['vis'] and rs.get('hint'): print('OVERLAP hint/', k, inter(rs['hint'], rs[k]), 'leanMeter/', k, inter(rs['leanMeter'], rs[k]) if rs.get('leanMeter') else None, flush=True)
    if rs.get('hint') and rs.get('leanMeter'): print('OVERLAP hint/leanMeter', inter(rs['hint'], rs['leanMeter']), flush=True)
    await t.shot(f'U_drive_hint{sfx}', 300)
    if mob:
        # ปุ่มบนจอ (pointer events)
        for bid, n in [('btnAccel', 60), ('btnRight', 30), ('btnLeft', 30), ('btnBrake', 60)]:
            v0 = await t.ev("[+(__game.v*3.6).toFixed(1), +(__game.phi*57.3).toFixed(1)]")
            await t.ev(f"document.getElementById('{bid}').dispatchEvent(new PointerEvent('pointerdown',{{bubbles:true}}))")
            r = await t.ev(STEP, [n, "(g)=>{ g.invuln = 99; }", None])
            await t.ev(f"document.getElementById('{bid}').dispatchEvent(new PointerEvent('pointerup',{{bubbles:true}}))")
            print('TBTN', bid, v0, '->', [r['v'], r['phi']], flush=True)
    # ---- ข้อความรถล้ม ----
    await t.ev(RESET, [-60, -1.6])
    f = await t.ev(r"""(()=>{const g=__game; g.v=2; let k=0; for(;k<60*4;k++){ g.input.btn.left=1; window.__upd(1/60); if(g.state==='fallen') break;} g.input.btn.left=0; return {t:+(k/60).toFixed(2), state:g.state};})()""")
    await t.ev(STEP, [20, None, None])
    print('FALL', J(f), 'LINES', J(await t.ev(LINES, 'warning')), flush=True)
    await t.shot(f'U_fall_msg{sfx}', 200)
    await t.ev(STEP, [150, None, None])
    # ---- ข้อความอื่น: เกินความเร็ว / ขอบทาง / หยุดเลยเส้น / ขยับเข้าใกล้ / ระวังชน (วัดการตัดบรรทัดจากข้อความจริงที่เกมใช้) ----
    for txt in ['เกินความเร็วที่กำหนด!', 'ระวังขอบทาง!', 'หยุดรถเลยเส้น', 'ระวังชน!']:
        await t.ev(f"__game.hud.warn({J(txt)}, 3000)")
        print('WARN', J(await t.ev(LINES, 'warning')), flush=True)
    # ---- หยุดเลยเส้น: ภาพจริงของข้อความ (เลนกลาง เร่งเลยเส้น) ----
    await t.ev(RESET, [-30, -1.6])
    r = await t.ev(STEP, [60 * 10, "(g)=>{ g.invuln=99; g.input.btn.accel = g.state==='drive'?1:0; }", ['backup', 'repos', 'creep', 'question']])
    print('PASS', r, 'LINES', J(await t.ev(LINES, 'warning')), flush=True)
    await t.shot(f'U_passed_msg{sfx}', 200)
    await t.ev("__game.input.btn.accel=0")
    # หลังหรี่จอ/ถอย: เดินเวลาเกมทีละ 0.5 วิ จนเข้า question แล้วถ่ายป้ายคำถามทันที (ป้ายอยู่ 2.8 วิ เวลาจริง)
    st = None; qshot = False
    # ภาพหน้าจอเครื่องนี้ช้ากว่า 2.8 วิ -> ยืดเวลาป้ายคำถาม (setTimeout 2800 ms) เฉพาะในสคริปต์ แล้วสั่งต่อเองหลังถ่าย
    await t.ev("(()=>{ if (!window.__st0) { window.__st0 = window.setTimeout; window.setTimeout = (fn, ms, ...a) => { if (ms === 2800) { window.__askFn = fn; return 0; } return window.__st0(fn, ms, ...a); }; } return 1; })()")
    for i in range(240):
        st = await t.ev("__game.state")
        if st == 'question' and not qshot:
            rq = dict(await t.ev(R, ['board', 'ask', 'question', 'speedVal', 'limitSign', 'hearts', 'score', 'levelTitle']))
            print('RECTS question', J(rq), flush=True)
            await t.ev("(()=>{ const e = document.getElementById('ask'); window.__askHold = e.hidden; return 1; })()")
            await t.shot(f'U_question{sfx}', 100); qshot = True
            await t.ev("(()=>{ window.setTimeout = window.__st0; if (window.__askFn) window.__askFn(); return __game.state; })()")
        if st == 'choose': break
        if st != 'question': await t.ev(STEP, [30, None, ['question', 'choose']])
        else: await t.pg.wait_for_timeout(500)
    print('STATE before choose', st, flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    await t.ev("window.__upd(1/60)")
    c = await t.ev(CIRC); print('CIRC', J(c), flush=True)
    print('HOTSPOTS', J(await t.ev("[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return [e.innerText.trim(), Math.round(r.width), Math.round(r.height)]})")), 'mirrors', await t.ev("__game.vmMirrors ? __game.vmMirrors.visible : 'none'"), 'lean', await t.ev("__game.leanMeter.hidden"), flush=True)
    await t.shot(f'U_choose{sfx}', 200)
    # ---- หมดเวลา -> ตกลง -> ตัวจับเวลา (R-31) ----
    tl = await t.ev("__game.timerLeft")
    await t.ev(STEP, [60 * 12, None, ['modal']]); await t.pg.wait_for_timeout(500)
    print('TIMEOUT', tl, J(await t.ev("[__game.state, document.getElementById('modal').innerText]")), flush=True)
    await t.shot(f'U_timeout{sfx}', 200)
    await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(800)
    print('AFTER OK', J(await t.ev("(()=>{const e=document.getElementById('timer'); return [__game.state, __game.timedOut, +__game.timerLeft.toFixed(2), e? !(e.hidden||getComputedStyle(e).display==='none') : null, [...document.querySelectorAll('#hotspots .hotspot')].map(h=>h.className)];})()")), flush=True)
    await t.ev(STEP, [60 * 5, None, None])
    print('AFTER OK +5s', J(await t.ev("[__game.state, +__game.timerLeft.toFixed(2)]")), flush=True)
    await t.shot(f'U_after_timeout{sfx}', 200)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
if __name__ == '__main__': run(go)
