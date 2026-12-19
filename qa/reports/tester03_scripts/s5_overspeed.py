# tester03 r2 — เร่งเกิน 60 กม./ชม. ดูข้อความเตือน (R-22) + หน้าจอล้ม (ชนขอบ) บนมือถือ 844x390
from t03lib import *
D = f"{IMG}/phone_ui2"
async def go(p):
    t = T(p, query='startY=-160', vw=844, vh=390, mobile=True)
    await t.open(); await t.ev(NOLOOP)
    await gshot(t, f'{D}/00_start_hint.png')
    ctl = "(g)=>{ if(g.state==='drive'){ g.pos.X=-1.6; g.heading=0; g.phi=0; g.input.btn.accel=1; } if (g.v*3.6>63) return false; }"
    r = await t.ev(STEP, [60 * 30, ctl, None]); print(r)
    await t.ev(STEP, [20, "(g)=>{ g.pos.X=-1.6; g.heading=0; g.phi=0; g.input.btn.accel=1; }", None])
    await gshot(t, f'{D}/01_overspeed.png')
    print(await t.ev("(()=>{const e=document.getElementById('warning');return e?[e.hidden,e.innerText,getComputedStyle(e).display]:null})()"))
    # ล้ม: ปล่อยให้เอียงมากจนล้ม
    r = await t.ev(STEP, [60 * 6, "(g)=>{ g.input.btn.accel=0; g.phi += 0.02; }", ['fallen']]); print(r)
    await t.ev(STEP, [30, None, None])
    await gshot(t, f'{D}/02_fallen.png')
    print(await t.ev("(()=>{const e=document.getElementById('warning');return e?[e.hidden,e.innerText]:null})()"))
    print(t.errs[:3]); await t.close()
run(go)
