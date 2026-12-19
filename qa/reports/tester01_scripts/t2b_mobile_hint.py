import json, t01lib
from t2blib import *
from t2_mobile import R, inter
async def go(p):
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=t01lib.ARGS)
    ctx = await b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True)
    pg = await ctx.new_page()
    await pg.goto(t01lib.BASE + '?startY=-60'); await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
    await pg.evaluate("document.querySelector('#intro .hit').click()")
    await pg.wait_for_function("__game.state==='drive'", timeout=90000)
    rs = dict(await pg.evaluate(R, ['hint', 'leanMeter', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'modeBtn']))
    print('at drive start', json.dumps(rs, ensure_ascii=False), flush=True)
    await pg.evaluate(FREEZE)
    await pg.evaluate("__game.hud.hint(__game.touch ? 'เอียงโทรศัพท์เพื่อเลี้ยว ขี่ช้ารถจะทรงตัวยาก' : 'x', 60000)")
    await pg.wait_for_timeout(800)
    rs = dict(await pg.evaluate(R, ['hint', 'leanMeter', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'modeBtn']))
    print('forced hint', json.dumps(rs, ensure_ascii=False), flush=True)
    for k in ['leanMeter', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'modeBtn']:
        if rs.get(k): print('overlap hint/', k, inter(rs['hint'], rs[k]), 'gap_y(hint bottom -> top of', k, ')', rs[k]['y'] - (rs['hint']['y'] + rs['hint']['h']), flush=True)
    await pg.screenshot(path=f'{t01lib.IMG}/M_drive_hint.png')
    await b.close()
run(go)
