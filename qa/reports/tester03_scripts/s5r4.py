# tester03 r4 — จุดเริ่ม (hint 6 วิแรก), เกิน 60 (เตือน), ล้ม (ข้อความใหม่ "รถล้ม! เร่งเครื่องฯ") ที่ W H ; HOLD ต้องมี 1200,2200,6000
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2]); MOB = W < 1000
D = f"{IMG}/ui_{W}"
WARN = "(()=>{const e=document.getElementById('warning');const b=e.getBoundingClientRect();return e?[e.hidden,e.innerText,getComputedStyle(e).display,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]:null})()"
HINT = "(()=>{const e=document.getElementById('hint');const b=e.getBoundingClientRect();return [e.hidden,e.style.opacity,e.innerText,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]})()"
async def go(p):
    t = T(p, query='startY=-160', vw=W, vh=H, mobile=MOB)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    await gshot(t, f'{D}/00_start_hint.png'); print('hint', await t.ev(HINT), flush=True)
    await t.ev(STEP, [120, "(g)=>{ g.heading=0; g.phi=0; }", None])
    await gshot(t, f'{D}/00b_start_hint_2s.png'); print('hint2', await t.ev(HINT), flush=True)
    await t.ev("window.__release(6000)"); await t.pg.wait_for_timeout(900)
    await gshot(t, f'{D}/00c_after_hint.png'); print('hint3', await t.ev(HINT), flush=True)
    ctl = "(g)=>{ if(g.state==='drive'){ g.pos.X=-1.6; g.heading=0; g.phi=0; g.input.btn.accel=1; } if (g.v*3.6>63) return false; }"
    r = await t.ev(STEP, [60 * 30, ctl, None]); print(r)
    await t.ev(STEP, [20, "(g)=>{ g.pos.X=-1.6; g.heading=0; g.phi=0; g.input.btn.accel=1; }", None])
    await gshot(t, f'{D}/01_overspeed.png'); print('os', await t.ev(WARN), flush=True)
    await t.ev("window.__release(1200)")
    # ชะลอแล้วปล่อยให้เอียงจนล้ม
    r = await t.ev(STEP, [60 * 4, "(g)=>{ g.input.btn.accel=0; g.input.btn.brake=g.v>6?1:0; g.heading=0; g.phi=0; }", None])
    r = await t.ev(STEP, [60 * 6, "(g)=>{ g.input.btn.accel=0; g.input.btn.brake=0; g.phi += 0.02; }", ['fallen']]); print('fall', r, flush=True)
    for i, n in enumerate([1, 20, 40]):
        await t.ev(STEP, [n, None, None])
        await gshot(t, f'{D}/02_fallen_{i}.png'); print('fallwarn', i, await t.ev(WARN), flush=True)
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z]})()")
        await multi(t, [{'p': [P[0] - 2.2, 1.2, P[2] + 2.6], 'l': [P[0], 0.4, P[2]], 'fov': 55},
                        {'p': [P[0] + 2.4, 0.5, P[2] - 1.0], 'l': [P[0], 0.3, P[2]], 'fov': 55}], 2, 1,
                    [f'{D}/02_fallen_{i}_ext_a.jpg', f'{D}/02_fallen_{i}_ext_b.jpg'])
    print('miny', await t.miny())
    await t.ev("window.__release(2200)")
    r = await t.ev(STEP, [60 * 5, "(g)=>{ g.input.btn.accel=1; }", ['drive']]); print('recover', r)
    await t.ev(STEP, [30, None, None]); await gshot(t, f'{D}/03_recovered.png'); print('w', await t.ev(WARN))
    print('errs', t.errs[:3]); await t.close()
run(go)
