import json
from t2lib import *
from t2geom import *
from t2_shots import SETUP, RUN_TO, CAM

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await to_choose(t)
    await t.ev(HIDEUI)
    out = []
    for kind in 'ABC':
        for X in [0.5, 1.5, 2.6, 3.5]:
            for Y in [-7.5, -6.5, -5]:
                await t.ev(SETUP, [kind, X, Y])
                r = await t.ev(RUN_TO, ['hit', None, None, 0])
                on = r['otherName']
                vg = await t.ev(f"window.__vgap(__game.player, __game.actors['{on}'])")
                # หลังชน: ระยะต่ำสุด (vertex) จนจบภาพ
                post = await t.ev(f"""(()=>{{const g=__game, an=window.__an, o=g.actors['{on}']; let m=1e9; let k=0; while(!an.done && k++<600){{ an.update(1/60); if(k%3===0) m=Math.min(m, window.__vgap(g.player,o)); }} return m;}})()""")
                row = dict(kind=kind, X=X, Y=Y, hitT=round(r['hitT'], 2) if r['hitT'] else None, other=on, vgap_at_hit=round(vg, 3), vgap_post_min=round(post, 3))
                print('V', json.dumps(row), flush=True); out.append(row)
    # คู่ moto-car ในข้อ B (ทุกตำแหน่ง) + ฉากปลอดภัย ทุกคู่
    for kind, pairs in [('B', [('motoLeft', 'carLeft')]), ('safe', [('player', 'carLeft'), ('player', 'motoLeft'), ('motoLeft', 'carLeft'), ('player', 'carOpposite'), ('carLeft','carOpposite'), ('motoLeft','carOpposite')])]:
        for X in [0.5, 1.5, 2.6, 3.5]:
            for Y in [-7.5, -6.5, -5]:
                await t.ev(SETUP, [kind, X, Y])
                m = await t.ev(r"""((pairs)=>{const g=__game, an=window.__an; const get=n=>n==='player'?g.player:g.actors[n]; const ms=an.movers.map(m=>m.obj);
                    const res={}; for(const [a,b] of pairs){ if(!ms.includes(get(a))||!ms.includes(get(b))) continue; res[a+'-'+b]={d:1e9,t:null}; }
                    let k=0; while(!an.done && k++<1200){ an.update(1/60); if(k%3) continue; for(const key in res){ const [a,b]=key.split('-'); const d=window.__vgap(get(a),get(b)); if(d<res[key].d) res[key]={d:+d.toFixed(3), t:+an.t.toFixed(2)}; } } return res;})""", pairs)
                print('P', kind, X, Y, json.dumps(m), flush=True)
    # ภาพมุมใกล้ ณ จังหวะชน (ไม่มีวงตัวเลือก)
    for kind, X, Y, views in [('A', 2.6, -7.5, [(-2.2, 1.3, 2.2), (0.01, 4.0, 0.0)]), ('C', 2.6, -7.5, [(2.4, 1.3, 2.0), (0.01, 4.0, 0.0)]), ('B', 2.6, -7.5, [(-2.2, 1.3, 2.2), (0.01, 4.0, 0.0)])]:
        await t.ev(SETUP, [kind, X, Y]); r = await t.ev(RUN_TO, ['hit', None, None, 0])
        for i, v in enumerate(views):
            await t.ev(CAM, ['player', r['otherName'], *v]); await t.shot(f'hitclose_{kind}_X{X}_Y{Y}_v{i}', 500)
    print('CONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()

run(go)
