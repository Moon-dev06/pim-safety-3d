from t03lib import *
async def go(p):
    t=T(p); await t.open(); await t.ev(NOLOOP)
    print(await t.ev("JSON.stringify({L:__game.L, pos:__game.pos, actors:Object.keys(__game.actors), npcs:(__game.npcs||[]).length})"))
    print(await t.ev("(()=>{const g=__game;const r=[];for(const [k,a] of Object.entries(g.actors)){const q={X:a.position.x,Y:-a.position.z};r.push([k,+q.X.toFixed(2),+q.Y.toFixed(2),a.visible, JSON.stringify(a.userData.size)])}return r})()"))
    print(t.loadT, t.errs[:3]); await t.close()
run(go)
