import json
from t2lib import *
from t2geom import *
from t2_shots import RUN_TO, CAM
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await to_choose(t)
    await t.ev(HIDEUI)
    for kind, X, Y, views in [('A', 2.6, -7.5, [(-2.2, 1.3, 2.2), (0.01, 4.5, 0.0)]), ('C', 2.6, -7.5, [(2.6, 1.2, 1.2), (0.01, 4.5, 0.0)]), ('B', 2.6, -7.5, [(-2.2, 1.3, 2.2), (0.01, 4.5, 0.0)]), ('B', 1.5, -7.5, [(-2.2, 1.3, 2.2), (0.01, 4.5, 0.0)])]:
        await t.ev(SETUP2, [kind, X, Y]); r = await t.ev(RUN_TO, ['hit', None, None, 0])
        vg = await t.ev(f"window.__vgap(__game.player, __game.actors['{r['otherName']}'])")
        print('HIT', kind, X, Y, r['t'], r['otherName'], 'vgap', round(vg, 3), flush=True)
        for i, v in enumerate(views):
            await t.ev(CAM, ['player', r['otherName'], *v]); await t.shot(f'hitclose_{kind}_X{X}_Y{Y}_v{i}', 500)
        # กล้องเกมจริง (chase) ณ เฟรมชน
        await t.ev("(()=>{const g=__game; g.camMode='chase'; for(let i=0;i<1;i++) g.updateCamera(1/60);})()")
        await t.shot(f'hitgame_{kind}_X{X}_Y{Y}', 500)
    # B X0.5 Y-7.5 : มอไซค์ B ซ้อนรถเก๋ง A ที่ t~6.4
    await t.ev(SETUP2, ['B', 0.5, -7.5]); r = await t.ev(RUN_TO, ['t', None, None, 6.38])
    d = await t.ev("window.__vgap(__game.actors.motoLeft, __game.actors.carLeft)"); print('PAIR moto-car', r['t'], round(d, 3), flush=True)
    for i, v in enumerate([(-3.0, 1.4, 2.5), (2.5, 1.4, -2.5), (0.01, 5.5, 0.0)]):
        await t.ev(CAM, ['motoLeft', 'carLeft', *v]); await t.shot(f'B_X0.5_Y-7.5_moto_car_overlap_v{i}', 500)
    await t.ev("(()=>{const g=__game; g.camMode='chase'; g.updateCamera(1/60);})()"); await t.shot('B_X0.5_Y-7.5_moto_car_overlap_game', 500)
    await t.close()
run(go)
