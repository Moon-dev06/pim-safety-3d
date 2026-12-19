from t03lib import *
NOLOOP = "(()=>{const g=__game; if(!window.__lp){window.__lp=g.loop.bind(g); g.loop=function(){ if(window.__noloop) return; window.__lp(); };} window.__noloop=true; return 1})()"
async def go(p):
    t=T(p, vw=int(sys.argv[1]), vh=int(sys.argv[2])); await t.open(); print('load',t.loadT)
    await t.ev(NOLOOP); await t.pg.wait_for_timeout(15000)
    for i in range(3):
        t0=time.time(); ms=await t.ev("(()=>{const g=__game;const t0=performance.now(); g.updateCamera(0); g.world.follow(g.player.position); g.render(); g.renderer.getContext().finish(); return performance.now()-t0})()")
        t1=time.time(); await t.pg.screenshot(path=f'{IMG}/probe/p2_{i}.png'); print('render ms',ms,'eval',t1-t0,'shot',time.time()-t1)
    # shadows off cost
    ms=await t.ev("(()=>{const g=__game;g.renderer.shadowMap.autoUpdate=false;const t0=performance.now(); g.render(); g.renderer.getContext().finish(); return performance.now()-t0})()"); print('noshadowupd',ms)
    ms=await t.ev("(()=>{const g=__game;g.camMode='x';const t0=performance.now(); g.render(); g.renderer.getContext().finish(); return performance.now()-t0})()"); print('no vm/mirror',ms)
    await t.close()
run(go)
