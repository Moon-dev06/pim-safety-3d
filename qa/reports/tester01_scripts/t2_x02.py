# ตำแหน่งหยุดชิดซ้ายสุดที่เกมยอม (X=0.2 ซึ่งเป็นค่าที่ผู้เล่นในเลนซ้ายถูกดันมา): วัดทุกคู่ทุกข้อ
import json
from t2lib import *
from t2geom import *
from t2_shots import RUN_TO, CAM
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM); await to_choose(t); await t.ev(HIDEUI)
    for Y in [-7.5, -6.5, -5]:
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, 0.2, Y])
            m = await t.ev(r"""(()=>{const g=__game, an=window.__an; const P=g.player; const nm=o=>o===P?'player':(Object.entries(g.actors).find(([k,v])=>v===o)||['?'])[0]; const ms=an.movers.map(m=>m.obj);
              const other=an.hit?an.hit.other.obj:null; const res={}; let atHit=null; let k=0;
              while(!an.done && k++<1300){ const h0=an.hitT; an.update(1/60); if(h0===null && an.hitT!==null && other) atHit=+window.__vgap(P,other).toFixed(3); if(k%3) continue;
                for(let i=0;i<ms.length;i++) for(let j=i+1;j<ms.length;j++){ const key=nm(ms[i])+'-'+nm(ms[j]); const d=window.__vgap(ms[i],ms[j]); if(!res[key]||d<res[key][0]) res[key]=[+d.toFixed(3), +an.t.toFixed(2), an.hitT!==null]; } }
              return {hitT: an.hitT===null?null:+an.hitT.toFixed(2), atHit, other: other?nm(other):null, pairs: res};})()""")
            print('X0.2', Y, kind, json.dumps(m), flush=True)
    await t.close()
run(go)
