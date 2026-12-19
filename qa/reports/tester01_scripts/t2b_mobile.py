# รอบ 2: จอ 844x390 (มือถือแนวนอน, จอสัมผัส): คำแนะนำ vs แถบทรงตัว vs ปุ่ม, ขนาดกรอบเลือก, ปุ่มบนจอกดแล้วทำงาน
import json, asyncio, t01lib
from t2blib import *
R = """((ids)=>ids.map(id=>{const e=document.getElementById(id); if(!e) return [id,null]; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
  return [id, {vis: !(e.hidden||cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0), x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height), text:(e.innerText||'').trim().slice(0,60)}]}))"""
def inter(a, b):
    return max(0, min(a['x']+a['w'], b['x']+b['w']) - max(a['x'], b['x'])) * max(0, min(a['y']+a['h'], b['y']+b['h']) - max(a['y'], b['y']))
async def go(p):
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=t01lib.ARGS)
    ctx = await b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=1)
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(t01lib.BASE + '?startY=-60'); await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
    print('touch', await pg.evaluate("__game.touch"), flush=True)
    await pg.screenshot(path=f'{t01lib.IMG}/M_title.png')
    await pg.evaluate("document.querySelector('#intro .hit').click()")
    await pg.wait_for_timeout(1500)
    # ถ้ามีหน้าขออนุญาต/เลือกโหมดเอียง ให้ดูภาพ
    await pg.screenshot(path=f'{t01lib.IMG}/M_after_start.png')
    print('after start state', await pg.evaluate("__game.state"), await pg.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.id+':'+b.innerText.trim().slice(0,20))"), flush=True)
    await pg.wait_for_function("__game.state==='drive'", timeout=90000)
    await pg.evaluate(FREEZE)
    ids = ['hint', 'leanMeter', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'nav', 'warning']
    rs = dict(await pg.evaluate(R, ids))
    print('RECTS drive', json.dumps(rs, ensure_ascii=False), flush=True)
    if rs.get('hint') and rs.get('leanMeter'):
        print('overlap hint/leanMeter px2', inter(rs['hint'], rs['leanMeter']), flush=True)
        for k in ['btnLeft', 'btnRight', 'btnAccel', 'btnBrake']:
            if rs.get(k) and rs[k]['vis']: print('overlap hint/', k, inter(rs['hint'], rs[k]), ' leanMeter/', k, inter(rs['leanMeter'], rs[k]), flush=True)
    await pg.screenshot(path=f'{t01lib.IMG}/M_drive_hint.png')
    # กดปุ่มเร่งบนจอ (touch) 1 วิ
    if rs.get('btnAccel') and rs['btnAccel']['vis']:
        a = rs['btnAccel']; v0 = await pg.evaluate("__game.v*3.6")
        await pg.evaluate("(()=>{const e=document.getElementById('btnAccel'); e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));})()")
        r = await pg.evaluate(STEP, [60, None, None])
        await pg.evaluate("(()=>{const e=document.getElementById('btnAccel'); e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));})()")
        print('btnAccel 1s', round(v0, 1), '->', r['v'], flush=True)
        await pg.evaluate("(()=>{const e=document.getElementById('btnRight'); e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));})()")
        r = await pg.evaluate(STEP, [30, None, None])
        await pg.evaluate("(()=>{const e=document.getElementById('btnRight'); e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));})()")
        print('btnRight 0.5s phi', r['phi'], flush=True)
        await pg.evaluate("(()=>{const e=document.getElementById('btnBrake'); e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));})()")
        r = await pg.evaluate(STEP, [60*4, "(g)=>{ if(g.state==='drive'){ g.phi*=0.8; } }", ['question','creep','fallen']])
        await pg.evaluate("(()=>{const e=document.getElementById('btnBrake'); e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));})()")
        print('btnBrake', r, flush=True)
    # ไปหน้าเลือก
    r = await pg.evaluate(STEP, [60*30, "(g)=>{ g.input.btn.accel = g.pos.Y<-20?1:0; g.input.btn.brake = g.pos.Y>-12?1:0; g.phi*=0.9; }", ['question']])
    await pg.evaluate("__game.input.btn.accel=0; __game.input.btn.brake=0")
    print('to question', r, flush=True)
    await pg.wait_for_function("__game.state==='choose'", timeout=90000); await pg.wait_for_timeout(800)
    hs = await pg.evaluate("[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return [e.innerText.trim(), Math.round(r.width), Math.round(r.height), Math.round(r.x), Math.round(r.y)]})")
    print('HOTSPOTS 844x390', hs, flush=True)
    await pg.screenshot(path=f'{t01lib.IMG}/M_choose.png')
    # แตะ C ด้วย touch
    c = [h for h in hs if h[0] == 'C'][0]
    await pg.touchscreen.tap(c[3] + c[1] / 2, c[4] + c[2] / 2); await pg.wait_for_timeout(1500)
    print('tap C ->', await pg.evaluate("[__game.state, __game.animKind]"), flush=True)
    print('ERRS', errs, flush=True)
    await b.close()
if __name__ == "__main__": run(go)
