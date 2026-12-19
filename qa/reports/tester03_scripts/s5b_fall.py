# tester03 r4 — hint 6 วิแรก (กัก 6000/6700) + ล้มกลางทาง (ข้อความใหม่) ที่ W H ; T03HOLD=2200,6000
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2]); MOB = W < 1000
D = f"{IMG}/ui_{W}"
WARN = "(()=>{const e=document.getElementById('warning');const b=e.getBoundingClientRect();return [e.hidden,e.innerText,getComputedStyle(e).display,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]})()"
HINT = "(()=>{const e=document.getElementById('hint');const b=e.getBoundingClientRect();return [e.hidden,e.style.opacity,e.innerText,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]})()"
async def go(p):
    t = T(p, query='startY=-165', vw=W, vh=H, mobile=MOB)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    await gshot(t, f'{D}/h0_hint.png'); print('hint', await t.ev(HINT), flush=True)
    await t.ev(STEP, [180, "(g)=>{ g.heading=0; g.phi=0; g.input.btn.accel=g.v<8?1:0; }", None])
    await gshot(t, f'{D}/h1_hint_3s.png'); print('hint3s', await t.ev(HINT), flush=True)
    await t.ev("window.__release(6000)"); await t.pg.wait_for_timeout(300); await gshot(t, f'{D}/h2_hint_fading.png')
    await t.ev("window.__release(6700)"); await gshot(t, f'{D}/h3_hint_gone.png'); print('hintgone', await t.ev(HINT), flush=True)
    r = await t.ev(STEP, [60 * 6, "(g)=>{ g.input.btn.accel=0; g.input.btn.brake=0; g.input.btn.left=0; if(g.state==='drive') g.phi += 0.03; }", ['fallen']]); print('fall', r, flush=True)
    for i, n in enumerate([1, 15, 40, 50]):
        await t.ev(STEP, [n, None, None])
        await gshot(t, f'{D}/f{i}_fallen.png'); print('fallwarn', i, await t.ev("__game.state"), await t.ev(WARN), flush=True)
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z]})()")
        await multi(t, [{'p': [P[0] - 2.2, 1.3, P[2] + 2.6], 'l': [P[0], 0.4, P[2]], 'fov': 55},
                        {'p': [P[0] + 2.4, 0.4, P[2] - 1.0], 'l': [P[0], 0.3, P[2]], 'fov': 55}], 2, 1,
                    [f'{D}/f{i}_ext_a.jpg', f'{D}/f{i}_ext_b.jpg'])
        print('pminY', await t.ev("window.__minY(__game.player)"), flush=True)
    await t.ev("window.__release(2200)"); await gshot(t, f'{D}/f9_after_warn.png')
    print('errs', t.errs[:3]); await t.close()
run(go)
