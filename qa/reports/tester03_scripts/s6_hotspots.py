# tester03 r2 — วงตัวเลือก A/B/C อยู่ในจอไหม เมื่อหยุดที่ X ต่างๆ (มือถือ 844x390 และ 1280x720)
from t03lib import *
D = f'{IMG}/hotspots'
HS = r"""(() => [...document.querySelectorAll('#hotspots > *, .hotspot, [class*=hotspot] > *')].map(e => { const r = e.getBoundingClientRect(); return [e.className, (e.innerText||'').trim().slice(0,3), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height), getComputedStyle(e).display]; }))()"""
async def go(p):
    for (W, H) in ((844, 390), (1280, 720)):
        t = T(p, query='startY=-30', vw=W, vh=H, mobile=W < 1000)
        await t.open(); await t.ev(NOLOOP)
        await t.ev(STEP, [60 * 30, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; g.input.btn.accel=0; }", ['question']])
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
        for X in (1.0, 2.2, 3.4):
            await t.ev(f"(()=>{{const g=__game; g.stopPos={{X:{X},Y:-0.4}}; g.resetToChoice(); g.updateHotspots(); return 1}})()")
            await t.ev("window.__rgame(0)")
            hs = await t.ev(HS); print(W, X, hs, flush=True)
            await gshot(t, f'{D}/{W}_X{X}.png')
        await t.close()
run(go)
