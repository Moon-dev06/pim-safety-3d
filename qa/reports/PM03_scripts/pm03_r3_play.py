# PM03 รอบ 3: เล่นเต็มรอบจากหน้า title (ไม่ใช้ startY) -> ขับ -> หยุด -> คำถาม -> เลือกผิด B, ผิด C, ถูก A -> การ์ด -> ฉากปลอดภัย -> จบด่าน -> เล่นอีกครั้ง
# ใช้: python3 pm03_r3_play.py desk|phone
# การขับ: หยุดลูปเวลาจริง (freeze) แล้วเดินเวลาเองทีละ 1/60 วิ ผ่าน update() จริงของเกม ; บังคับด้วย input.btn (ปุ่มเดียวกับคีย์บอร์ด/ปุ่มจอ) ไม่ได้แก้ค่า phi/X ของเกม
#   ตัวคุม (ประคองทรงตัว+เลน) คำนวณจากสถานะเกม แล้วกดปุ่มซ้าย/ขวา/เร่ง/เบรก เหมือนคนกด ; คลิกทุกปุ่ม UI ด้วยเมาส์/แตะจริง
import asyncio, json, sys, time, os
from playwright.async_api import async_playwright

TAG = sys.argv[1] if len(sys.argv) > 1 else 'desk'
BASE = 'http://localhost:8771/index.html'
IMG = f'/home/claude/pim-3d/qa/reports/img/PM03_r3/{TAG}'
os.makedirs(IMG, exist_ok=True)
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
VP = {'desk': dict(viewport={'width': 1280, 'height': 720}),
      'phone': dict(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True, device_scale_factor=1)}[TAG]
def J(x): return json.dumps(x, ensure_ascii=False)
LOG = open(f'{IMG}/play.log', 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()

FREEZE = """(() => { const g = __game; if (!window.__upd) { window.__upd = g.update.bind(g);
  g.update = function (dt) { if (window.__freeze) return; window.__upd(dt); }; } window.__freeze = true; return true; })()"""
UI = """(()=>{ if(!window.__game||!__game.pos) return {state:"loading"}; const t=id=>{const e=document.getElementById(id); if(!e) return null; const cs=getComputedStyle(e); return (e.hidden||cs.display==='none'||cs.visibility==='hidden')?null:(e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,200)};
 return {state:__game.state, kind:__game.animKind||null, X:+__game.pos.X.toFixed(2), Y:+__game.pos.Y.toFixed(2), kmh:+(__game.v*3.6).toFixed(1), phi:+(__game.phi*57.3).toFixed(1), hearts:__game.hearts, score:Math.round(__game.score),
   nav:t('nav'), warning:t('warning'), hint:t('hint'), caption:t('caption'), modal:t('modal'), ask:t('ask'), board:t('board'), lesson:t('lesson'), timer:t('timer'),
   spots:[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return e.innerText.trim()+':'+e.className.replace('hotspot','').trim()+'@'+Math.round(r.x)+','+Math.round(r.y)+','+Math.round(r.width)+'x'+Math.round(r.height)})}})()"""
# ตัวคุม: กดปุ่มซ้าย/ขวาเพื่อพาเอียงไปที่มุมที่ต้องการ (ประคอง + รักษาเลน X0) ; mode: 'cruise' | 'fall' (กดซ้ายค้างให้ล้ม) | 'brake'
DRIVE = r"""(([n, X0, vT, mode, stopY]) => { const g = __game, b = g.input.btn, K = 2.4, ML = 34 / 57.2958; let k = 0; const out = [];
  for (; k < n; k++) {
    const s = g.state;
    if (s === 'drive') {
      const slow = Math.max(0, Math.min(1, 1 - g.v / 6)), lam = 2.3 + 6 * slow * slow;
      const hd = Math.max(-0.2, Math.min(0.2, 0.12 * (g.pos.X - X0)));
      const pd = Math.max(-0.3, Math.min(0.3, 2.0 * (g.heading - hd)));
      const cmd = g.phi - (5 * (g.phi - pd) + lam * Math.sin(g.phi)) / K;
      const L = Math.max(-1, Math.min(1, cmd / ML)); const cur = g.input._keyLean;
      b.left = 0; b.right = 0;
      if (mode === 'fall') { b.left = 1; }
      else if (L > cur + 0.04) b.right = 1; else if (L < cur - 0.04) b.left = 1;
      b.accel = (mode !== 'brake' && g.v * 3.6 < vT) ? 1 : 0;
      b.brake = (mode === 'brake' || g.pos.Y > stopY) ? 1 : 0;
      if (b.brake) b.accel = 0;
    } else { b.left = 0; b.right = 0; b.brake = 0; b.accel = (s === 'fallen' && mode !== 'brake') ? 1 : 0; }
    window.__upd(1 / 60);
    if (mode === 'fall' && g.state === 'fallen') { out.push('FELL@' + g.pos.Y.toFixed(1)); break; }
    if (['question', 'choose'].includes(g.state)) break;
  }
  b.left = 0; b.right = 0;
  return {k, state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), kmh: +(g.v * 3.6).toFixed(1), phi: +(g.phi * 57.3).toFixed(1), head: +(g.heading * 57.3).toFixed(1), out}; })"""
STEPANIM = r"""((T) => { const g = __game; let k = 0; while (g.state === 'anim' && g.anim && g.anim.t < T && k++ < 60 * 30) window.__upd(1 / 60);
  return {state: g.state, t: g.anim ? +g.anim.t.toFixed(2) : null, hitT: g.anim && g.anim.hitT != null ? +g.anim.hitT.toFixed(2) : null}; })"""
STEPALL = r"""((maxS) => { const g = __game; let k = 0; while (g.state === 'anim' && k++ < 60 * maxS) window.__upd(1 / 60); return g.state; })"""

class R:
    pass

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        ctx = await b.new_context(**VP)
        pg = await ctx.new_page()
        pg.set_default_timeout(180000)
        await pg.route(lambda u: 'fonts.googleapis' in u or 'fonts.gstatic' in u, lambda r: r.abort())
        errs, cons = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: cons.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
        n = [0]
        async def shot(name, wait=400):
            await pg.wait_for_timeout(wait)
            n[0] += 1
            path = f'{IMG}/{n[0]:02d}_{name}.png'
            await pg.screenshot(path=path, timeout=180000)
            P('SHOT', os.path.basename(path), J(await pg.evaluate(UI)))
        async def click_sel(sel):
            r = await pg.evaluate(f"(()=>{{const e=document.querySelector({json.dumps(sel)}); if(!e) return null; const r=e.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2]}})()")
            if r is None: raise RuntimeError('no ' + sel)
            if TAG == 'phone': await pg.touchscreen.tap(r[0], r[1])
            else: await pg.mouse.click(r[0], r[1])
        async def click_spot(key):
            r = await pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll('#hotspots .hotspot')].find(e=>e.innerText.trim()==='{key}'); const r=e.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2]}})()")
            if TAG == 'phone': await pg.touchscreen.tap(r[0], r[1])
            else: await pg.mouse.click(r[0], r[1])
        t0 = time.time()
        await pg.goto(BASE, timeout=180000)
        await pg.wait_for_timeout(1500)
        await shot('loading', 0)
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
        P('LOAD_s', round(time.time() - t0, 1))
        await shot('title', 1500)
        await click_sel('#intro .hit')
        await pg.wait_for_timeout(200)
        await shot('topic', 0)
        await pg.wait_for_function("__game.state==='drive'", timeout=60000)
        await pg.evaluate(FREEZE)
        await shot('drive_start', 300)
        X0 = -1.6
        # ขับ: ทุก ~2 วิเกมถ่ายหนึ่งภาพ ; desk มีการล้มตั้งใจหนึ่งครั้งที่ราว Y -120 (ดูข้อความล้ม + ลุก)
        fell = (TAG != 'desk')
        i = 0
        while True:
            st = await pg.evaluate("__game.state")
            if st in ('question', 'choose'): break
            Y = await pg.evaluate("__game.pos.Y")
            if not fell and Y > -125:
                r = await pg.evaluate(DRIVE, [60 * 4, X0, 30, 'fall', 99])
                P('FALL', J(r))
                await shot('fallen_msg', 200)
                r = await pg.evaluate("(()=>{const g=__game; let k=0; while(g.state==='fallen' && k++<600){ g.input.btn.accel=1; window.__upd(1/60);} g.input.btn.accel=0; return [g.state, k];})()")
                P('GETUP', J(r)); await shot('after_getup', 200)
                fell = True
                continue
            mode = 'cruise'
            r = await pg.evaluate(DRIVE, [120 if Y < -40 else 60, X0, 40 if Y < -45 else 30, mode, -16])
            i += 1
            if i % 2 == 0 or r['Y'] > -40 or r['state'] != 'drive':
                await shot(f"drive_Y{int(r['Y'])}", 150)
            P('DRV', J(r))
            if i > 200: break
        # ระหว่าง question/creep/backup
        for k in range(40):
            st = await pg.evaluate("__game.state")
            if st == 'choose': break
            if st in ('creep', 'backup', 'repos', 'drive', 'fallen'):
                r = await pg.evaluate("(()=>{const g=__game; for(let k=0;k<45;k++){ g.input.btn.accel=0; g.input.btn.brake=1; window.__upd(1/60); if(g.state==='question'||g.state==='choose') break;} g.input.btn.brake=0; return [g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)];})()")
                P('PRE', J(r))
            if k in (0, 3): await shot('question', 100)
            await pg.wait_for_timeout(500)
        await pg.wait_for_function("__game.state==='choose'", timeout=90000)
        await shot('choose_1', 1200)
        # ผิด B แล้ว ผิด C
        for key in ['B', 'C']:
            await click_spot(key)
            await pg.wait_for_function("__game.state==='anim'", timeout=90000)
            for T in [1.0, 3.0, 5.0, 6.5, 7.5, 8.5]:
                r = await pg.evaluate(STEPANIM, T)
                await shot(f'anim{key}_t{T}', 250)
                if r['state'] != 'anim': break
            P('ANIM', key, J(r), 'end', await pg.evaluate(STEPALL, 30))
            await pg.wait_for_function("document.querySelector('#modal .btn') && __game.state==='modal'", timeout=90000)
            await shot(f'popup_{key}', 900)
            await click_sel('#modal .btn')
            await pg.wait_for_function("__game.state==='choose'", timeout=90000)
            await shot(f'choose_after_{key}', 1200)
        await click_spot('A')
        await pg.wait_for_function("__game.state==='anim'", timeout=90000)
        for T in [1.0, 3.0, 5.0, 6.5, 7.3, 8.0, 9.5]:
            r = await pg.evaluate(STEPANIM, T)
            await shot(f'animA_t{T}', 250)
            if r['state'] != 'anim': break
        P('ANIM A', J(r), 'end', await pg.evaluate(STEPALL, 30))
        await pg.wait_for_function("!document.getElementById('lesson').hidden", timeout=90000)
        await shot('lesson', 1800)
        P('LESSON', J(await pg.evaluate("document.getElementById('lesson').innerText")))
        await click_sel('#lesson .next')
        await pg.wait_for_function("__game.state==='anim'", timeout=90000)
        for T in [1.0, 4.0, 8.0, 11.0]:
            r = await pg.evaluate(STEPANIM, T)
            await shot(f'safe_t{T}', 250)
            if r['state'] != 'anim': break
        P('SAFE end', await pg.evaluate(STEPALL, 30))
        await pg.wait_for_function("document.querySelector('#modal .btn') && __game.state==='modal'", timeout=90000)
        await shot('complete', 1500)
        P('COMPLETE', J(await pg.evaluate("document.getElementById('modal').innerText")))
        await click_sel('#modal .btn')
        await pg.wait_for_timeout(3500)
        await shot('replay', 300)
        P('ERRS', J(errs)); P('CONSOLE', J([c for c in cons if 'GPU stall' not in c][:30]))
        P('TOTAL_s', round(time.time() - t0, 1))
        await b.close()
asyncio.run(main())
