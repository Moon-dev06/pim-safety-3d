from t03lib import *
async def go(p):
    t=T(p); await t.open(); print('load',t.loadT)
    print(await t.ev("JSON.stringify({pos:__game.pos,st:__game.state,npcs:__game.npcs.length, cam:__game.camMode})"))
    for i in range(3):
        t0=time.time(); await t.shot(f'probe_{i}','probe'); print('shot',time.time()-t0)
    t0=time.time(); r=await t.step(120,"(g)=>{g.input.btn.accel=1}"); print(r,time.time()-t0)
    print(await t.miny())
    print(await t.ev("(()=>{const g=__game;const r={};g.scene.traverse(o=>{if(o.isMesh){const k=o.material&&o.material.name;}});return Object.keys(g).join(',')})()"))
    print(t.errs, t.cons[:5]); await t.close()
run(go)
