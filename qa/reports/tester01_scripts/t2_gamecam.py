# ภาพจากกล้องเกมจริง (chase) ณ เฟรมชน ข้อ C และ A — ดูว่าเห็นช่องว่างระหว่างรถไหม
import json
from t2lib import *
from t2geom import *
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await to_choose(t)
    print('stopPos', await t.ev("JSON.stringify(__game.stopPos)"), flush=True)
    for key in ['C', 'A']:
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
        await t.ev(f"__game.onChoose('{key}')")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=60000)
        r = await t.ev(r"""(()=>{const g=__game; const an=g.anim; let k=0; while(g.state==='anim' && an.hitT===null && k++<1500){ window.__upd(1/60); g.updateCamera(1/60);} 
           const o=an.hit.other.obj; return {t:+an.t.toFixed(2), vgap:+window.__vgap(g.player,o).toFixed(3)};})()""")
        print('GAMECAM', key, json.dumps(r), flush=True)
        await t.shot(f'G_{key}_hit_gamecam', 400)
        await t.pg.screenshot(path=f'{t01lib.IMG}/G_{key}_hit_gamecam_zoom.png', clip={'x': 340, 'y': 160, 'width': 600, 'height': 340})
        await t.ev("(()=>{const g=__game; let k=0; while(g.state==='anim' && k++<2000) window.__upd(1/60);})()")
        if key == 'C':
            await t.pg.wait_for_function("document.querySelector('#modal .btn')", timeout=60000)
            await t.ev("document.querySelector('#modal .btn').click()")
    await t.close()
run(go)
