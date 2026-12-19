# รอบ 7: หน่วยความจำ/ทรัพยากร GPU ต่อรอบเล่น (เล่นจบด่าน -> "เล่นอีกครั้ง" ซ้ำ 4 รอบ) — สงสัยรั่ว เพราะ chrome ล่มหลังกดเล่นอีกครั้งซ้ำ 2 ครั้ง
from t7lib import *
import t7_flow as F
INFO = "(()=>{const g=__game; const r=g.renderer; let n=0, tri=0; g.scene.traverse(o=>{ if(o.isMesh){ n++; } }); const m=performance.memory; return {state:g.state, heapMB: m? +(m.usedJSHeapSize/1048576).toFixed(1):null, geoms:r.info.memory.geometries, tex:r.info.memory.textures, progs:(r.info.programs||[]).length, sceneMeshes:n, sceneChildren:g.scene.children.length, npcs:(g.npcs||[]).length};})()"
FF = r"""((st)=>{const g=__game; let k=0; while(g.state!==st && k++<60*60) window.__upd(1/60); return [g.state, k];})"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    print('TITLE', J(await t.ev(INFO)), flush=True)
    await t.start(wait_drive=True); await t.ev(FREEZE)
    for cyc in range(4):
        await t.ev("window.__freeze=false"); await t.pg.wait_for_function("__game.state==='drive'", timeout=120000); await t.ev("window.__freeze=true")
        print('CYC', cyc, 'drive', J(await t.ev(INFO)), flush=True)
        await t.ev("(()=>{const g=__game; g.input.btn.brake=1; return 1;})()")
        await t.ev(FF, 'question'); await t.ev("(()=>{__game.input.btn.brake=0; return 1;})()")
        print('ST', await t.ev(FF, 'choose'), flush=True); await t.pg.wait_for_function("__game.state==='choose'", timeout=60000); await t.pg.wait_for_timeout(500)
        await F.clickspot(t, 'A'); await t.ev(FF, 'modal')
        await t.pg.wait_for_function("!document.getElementById('lesson').hidden", timeout=60000)
        await t.ev("document.querySelector('#lesson .next').click()")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=60000); await t.ev(FF, 'modal')
        await t.pg.wait_for_function("document.querySelector('#modal .btn')", timeout=60000)
        print('CYC', cyc, 'complete', J(await t.ev(INFO)), flush=True)
        await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(1500)
        await t.ev("(()=>{const g=__game; let k=0; while(g.state!=='drive' && k++<600) window.__upd(1/60); g.pos.Y=-30; g.pos.X=2.0; g.syncPlayer(); return g.state;})()")
    await t.ev("window.__norender=false"); await t.pg.wait_for_timeout(3000)
    print('END', J(await t.ev(INFO)), flush=True)
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
run(go)
