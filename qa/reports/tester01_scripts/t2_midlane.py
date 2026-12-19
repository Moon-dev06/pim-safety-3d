# ขี่ตรงจากจุดเริ่มจริงในเลนเดิม (X=-1.6 ไม่เลี้ยว) แล้วเบรกหยุดก่อนเส้น -> ตำแหน่งหยุด + ข้อ A/B/C
import json, sys
from t2lib import *
from t2geom import *
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(); await t.ev(FREEZE)
    import sys
    if len(sys.argv)>1: await t.ev(f'window.__forceX={sys.argv[1]}')
    rows = await t.ev(r"""(()=>{const g=__game; const rows=[]; let k=0; for(;k<60*40;k++){ g.invuln = 0; g.input.btn.accel = g.pos.Y<-30?1:0; g.input.btn.brake = g.pos.Y>-12?1:0; if(window.__forceX!==undefined && g.state==='drive' && g.pos.Y>-60) g.pos.X += Math.max(-0.05, Math.min(0.05, window.__forceX-g.pos.X)); g.phi*=0.9; window.__upd(1/60); if(g.state==='backup'){ const dA=window.__vgap(g.player,g.actors.carLeft), dB=window.__vgap(g.player,g.actors.motoLeft); window.__bk=window.__bk||{A:9,B:9}; if(dA<window.__bk.A){window.__bk.A=+dA.toFixed(3); window.__bk.AY=+g.pos.Y.toFixed(2);} if(dB<window.__bk.B){window.__bk.B=+dB.toFixed(3); window.__bk.BY=+g.pos.Y.toFixed(2);} }
        if(k%30===0||g.state!=='drive') rows.push([+(k/60).toFixed(1), g.state, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.v*3.6).toFixed(1), +(g.heading*57.3).toFixed(0)]); if(['question'].includes(g.state)) break; }
      return {rows: rows.filter((r,i)=>i%3===0||r[1]!=="drive").slice(0,60).filter((r,i,a)=>r[1]==="drive"?true:(i===0||a[i-1][1]!==r[1])), passed:g.passedLine, backupMinGap: window.__bk, stopPos: g.stopPos, score:g.score, carA: g.actors.carLeft.position.toArray().map(v=>+v.toFixed(2)), gapPlayerCarA: +window.__vgap(g.player, g.actors.carLeft).toFixed(3)};})()""")
    print('MIDLANE', json.dumps(rows), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=90000); await t.pg.wait_for_timeout(500)
    await t.shot('ML_choose_pos'+('_nat' if len(sys.argv)<2 else ''), 300)
    await t.ev("(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x+0.01, 9, p.z); g.camera.lookAt(p.x, 0, p.z);})()")
    await t.shot('ML_topview_before_choice'+('_nat' if len(sys.argv)<2 else ''), 400)
    await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
    for key in ['A']:
        await t.ev(f"__game.onChoose('{key}')")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=60000)
        r = await t.ev(r"""(()=>{const g=__game; const an=g.anim; let k=0; while(g.state==='anim' && an.hitT===null && k++<1500){ window.__upd(1/60); g.updateCamera(1/60);} return {hitT:an.hitT===null?null:+an.hitT.toFixed(2), vgap:+window.__vgap(g.player, an.hit.other.obj).toFixed(3)};})()""")
        print('MIDLANE choose', key, json.dumps(r), flush=True)
        await t.shot(f'ML_{key}_hit'+('_nat' if len(sys.argv)<2 else ''), 400)
    print('CONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
run(go)
