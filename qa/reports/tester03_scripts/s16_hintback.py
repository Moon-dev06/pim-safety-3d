# r5c G-67: คำแนะนำกลับมาหลังคำเตือนหาย (เวลาจริง ไม่กักเวลา)
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2])
D = f'{IMG}/hint_{W}'
S = "(()=>{const h=document.getElementById('hint'),w=document.getElementById('warning');return {t:+performance.now().toFixed(0),hint:[h.hidden,getComputedStyle(h).opacity],warn:[w.hidden,w.innerText]}})()"
async def go(p):
    t = T(p, query='startY=-150', vw=W, vh=H)
    await t.open(start=False)
    await t.ev("document.querySelector('#intro .hit').click()")
    await t.pg.wait_for_function("__game.state==='drive'", timeout=60000)
    await t.ev("window.__t0=performance.now(); __game.hud.hint(document.getElementById('hint').textContent || '← → เอียงรถ ↑ เร่ง ↓ เบรก', 120000); __game.hud.warn('ระวังขอบทาง!', 1200)")
    os.makedirs(D, exist_ok=True)
    for i in range(4):
        s = await t.ev(S); s['dt'] = s['t'] - await t.ev("window.__t0"); print(json.dumps(s, ensure_ascii=False), flush=True)
        await t.pg.screenshot(path=f'{D}/{i:02d}_{int(s["dt"])}ms.jpg', type='jpeg', quality=80)
        await t.pg.wait_for_timeout(1500)
    await t.close()
run(go)
