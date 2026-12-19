# tester03 r4 — วง A/B/C ที่ 6 จุดจอด (X 1.0/1.5/2.0 × Y -5/-6.5/-8) ที่ W H
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2])
D = f'{IMG}/hotspots_{W}'
HS = r"""(() => [...document.querySelectorAll('#hotspots > *, .hotspot, [class*=hotspot] > *')].map(e => { const r = e.getBoundingClientRect(); return [e.className, (e.innerText||'').trim().slice(0,3), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height), getComputedStyle(e).display]; }))()"""
async def go(p):
    t = T(p, query='startY=-30', vw=W, vh=H, mobile=W < 1000)
    await t.open(); await t.ev(NOLOOP)
    await t.ev(STEP, [60 * 30, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; g.input.btn.accel=0; }", ['question']])
    await t.ev("window.__release && window.__release(2800)")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    for X, Y in ((1.0, -5), (1.5, -5), (2.0, -5), (1.0, -6.5), (2.0, -6.5), (1.5, -8)):
        await t.ev(f"(()=>{{const g=__game; g.stopPos={{X:{X},Y:{Y}}}; g.resetToChoice(); g.updateHotspots(); return 1}})()")
        await t.ev(STEP, [2, None, None]); await t.ev("window.__rgame(0)")
        hs = await t.ev(HS); print(W, X, Y, hs, flush=True)
        await gshot(t, f'{D}/X{X}_Y{Y}.png')
    await t.close()
run(go)
