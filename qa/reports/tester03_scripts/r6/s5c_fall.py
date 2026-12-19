# tester03 r4 — บังคับล้ม (ตั้ง phi เกิน FALL_LEAN ระหว่างขี่) ดูข้อความ "รถล้ม! เร่งเครื่องฯ" + ท่าล้ม ; T03HOLD=2200
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2]); MOB = W < 1000
D = f"{IMG}/fall_{W}"
WARN = "(()=>{const e=document.getElementById('warning');const b=e.getBoundingClientRect();return [e.hidden,e.innerText,Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]})()"
async def go(p):
    t = T(p, query='startY=-150', vw=W, vh=H, mobile=MOB)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    r = await t.ev(STEP, [120, "(g)=>{ if(g.state==='drive'){ g.pos.X=-1.6; g.heading=0; g.input.btn.accel=g.v<7?1:0; if(g.v>5) g.phi=0.9; } }", ['fallen']]); print('fall', r, flush=True)
    for i, n in enumerate([2, 15, 30, 60]):
        await t.ev(STEP, [n, None, None])
        await gshot(t, f'{D}/f{i}.png'); print(i, await t.ev("__game.state"), await t.ev(WARN), flush=True)
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z]})()")
        await multi(t, [{'p': [P[0] - 2.6, 1.3, P[2] + 2.6], 'l': [P[0], 0.4, P[2]], 'fov': 55},
                        {'p': [P[0] - 3.0, 0.35, P[2] - 0.5], 'l': [P[0], 0.3, P[2]], 'fov': 55}], 2, 1,
                    [f'{D}/f{i}_ext_a.jpg', f'{D}/f{i}_ext_b.jpg'])
        print('pminY', await t.ev("window.__minY(__game.player)"), flush=True)
    await t.close()
run(go)
