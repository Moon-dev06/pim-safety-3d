# tester03 r4 — G-45: WebGL context lost -> restored (WEBGL_lose_context) : ตรวจว่าเกมรีโหลดเอง ไม่ค้างดำ
from t03lib import *
D = f"{IMG}/ctxloss"
async def go(p):
    t = T(p, query='startY=-150', vw=1280, vh=720)
    await t.open(); await t.ev(NOLOOP)
    await gshot(t, f'{D}/0_before.png')
    await t.ev("(()=>{ window.__lc = __game.renderer.getContext().getExtension('WEBGL_lose_context'); window.__lc.loseContext(); setTimeout(()=>window.__lc.restoreContext(), 1500); return 1 })()")
    await t.pg.wait_for_timeout(1000); await t.pg.screenshot(path=f'{D}/1_lost.png')
    try:
        await t.pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
        await t.pg.wait_for_timeout(2000)
        print('reloaded url', t.pg.url, await t.ev("__game.state"))
    except Exception as e:
        print('no reload', e)
    await t.pg.screenshot(path=f'{D}/2_after_restore.png')
    print([c for c in t.cons if 'detached' in c or 'CTX' in c][:5], len([c for c in t.cons if 'detached' in c]))
    await t.close()
run(go)
