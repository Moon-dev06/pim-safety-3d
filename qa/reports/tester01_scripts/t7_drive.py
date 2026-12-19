# รอบ 7: ขี่จริงจากจุดเริ่ม (Y -172) ด้วยตัวขับอัตโนมัติที่ "เอียงรถ" (ผ่าน input.lean ไม่แก้ตำแหน่งตรง) -> หยุดในโซน -> หน้าเลือก
#  ระหว่างทาง: บันทึกรถทุกคัน (NPC สวน/ทางเดียวกัน) ทุก 6 เฟรม : ศูนย์กลาง + ความกว้าง/ยาว + ทิศ -> เทียบกับขอบถนนจริงจากการยิงรังสีลงฉาก (ไม่ใช้ค่าจาก manifest อย่างเดียว)
#  ภาพ POV ระหว่างทาง (ทุก ~20 ม.) + มุมบนเหนือแยก (รถเลี้ยวเข้าซอย / รถสวนผ่านช่องกลับรถ)
import sys, json
from t7lib import *
SETUP = r"""(()=>{const g=__game; const I=g.input; I._u0=I._u0||I.update; I.update=function(){ this.lean=window.__L||0; this.throttle=window.__T||0; this.brake=window.__B||0; }; return 1;})()"""
# ยิงรังสีลงหาพื้นผิวฉาก (ไม่รวมรถ) -> ความสูงพื้นผิวสูงสุดที่ต่ำกว่า 2.4 ม.
HGRID = r"""(([x0,x1,y0,y1,sx,sy])=>{const g=__game; const T=g.player.position.constructor; const rc=new (window.__RC)(); const skip=new Set(); const mark=o=>o.traverse(c=>skip.add(c));
  mark(g.player); for(const k in g.actors) mark(g.actors[k]); (g.npcs||[]).forEach(n=>mark(n.obj)); if(g.vmScene) mark(g.vmScene);
  const meshes=[]; g.scene.traverse(o=>{ if(o.isMesh && o.visible && !skip.has(o) && !o.isSprite && !(o.material&&o.material.transparent&&o.material.depthWrite===false)) meshes.push(o); });
  rc.far=3.0; const out=[]; const dn=new T(0,-1,0);
  for(let y=y0;y<=y1+1e-6;y+=sy){ const row=[]; for(let x=x0;x<=x1+1e-6;x+=sx){ rc.set(new T(x,2.4,-y), dn); const h=rc.intersectObjects(meshes,false); row.push(h.length? +(2.4-h[0].distance).toFixed(2): null); } out.push(row); }
  return {x0,x1,y0,y1,sx,sy,n:meshes.length,rows:out}; })"""
LOG = r"""(()=>{const g=__game; return g.npcs.map(n=>{const s=n.obj.userData.size||{}; return [n.actor||'', n.dir, +n.X.toFixed(2), +n.Y.toFixed(2), +(s.w||0).toFixed(2), +(s.l||0).toFixed(2), n.turn?1:0, +(n.obj.rotation.y).toFixed(2), n.obj.uuid.slice(0,6)];});})()"""
# ตัวขับ: เป้าหมาย X ตามช่วง Y (ขี่เลนซ้าย/กลาง แล้วชิดขวาเตรียมกลับรถ), คุมด้วย lean แบบ PD บน heading ; เร่งให้ ~targetV ; เบรกที่ brakeAt
DRIVE = r"""(([plan, vT, brakeAt, maxF, logEvery])=>{const g=__game; const rows=[]; let k=0; const ev=[]; let last=g.state;
  const tx=(Y)=>{ let x=plan[0][1]; for(const [y,X] of plan) if(Y>=y) x=X; return x; };
  for(;k<maxF;k++){ const s=g.state; if(s!==last){ ev.push([k, s, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), g.hearts, +g.score.toFixed(1)]); last=s; }
    if(s==='question'||s==='choose') break;
    if(s==='drive'){ const ex=tx(g.pos.Y)-g.pos.X; const hdes=Math.max(-0.25,Math.min(0.25,-ex*0.12)); const eh=g.heading-hdes; window.__L=Math.max(-1,Math.min(1, eh*3.0 + g.phi*0.3 - (g.yawRate||0)*0.4));
      const v=g.v*3.6; window.__T = (g.pos.Y<brakeAt && v<vT)?1:0; window.__B = g.pos.Y>=brakeAt?1:0; }
    else { window.__L=0; window.__T=0; window.__B=0; }
    window.__upd(1/60);
    if(k%logEvery===0) rows.push([k, s, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.v*3.6).toFixed(1), +(g.phi*57.3).toFixed(1)]);
    if(k%6===0){ (window.__NL=window.__NL||[]).push([k, +g.pos.Y.toFixed(1), g.npcs.map(n=>{const s=n.obj.userData.size||{}; return [n.actor||'', n.dir, +n.X.toFixed(2), +n.Y.toFixed(2), +(s.w||0).toFixed(2), +(s.l||0).toFixed(2), n.turn?1:0, n.obj.uuid.slice(0,4)];})]); }
    if(window.__SHOTAT && g.pos.Y>=window.__SHOTAT[0]){ window.__SHOTAT.shift(); k++; break; } }
  g.updateCamera(1/60); return {k, state:g.state, X:+g.pos.X.toFixed(2), Y:+g.pos.Y.toFixed(2), v:+(g.v*3.6).toFixed(1), phi:+(g.phi*57.3).toFixed(1), hearts:g.hearts, score:+g.score.toFixed(1), ev, rows:rows.slice(-3)}; })"""
TOP = "((h)=>{const g=__game; const V=g.player.position.constructor; g.renderer.clippingPlanes=[{normal:new V(0,-1,0), constant:6.5}]; g.camMode='free'; const p=g.player.position; g.camera.position.set(p.x+6, h, p.z-25); g.camera.lookAt(p.x+6, 0, p.z-25.01); g.camera.updateMatrixWorld(true); return 1;})"
CLIPOFF = "(()=>{__game.renderer.clippingPlanes=[]; __game.camMode='pov'; return 1;})()"
async def go(p):
    tag = sys.argv[1] if len(sys.argv) > 1 else 'mid'
    plans = {'mid': [[-999, -1.6], [-95, 1.8], [-60, 2.4]], 'left': [[-999, -5.0], [-60, -4.5]], 'right': [[-999, 0.0], [-80, 3.0]]}
    t = await T(p, '').open()
    await t.start(wait_drive=True)
    await t.ev(FREEZE); await t.ev(SETUP)
    print('START', J(await t.ev("[__game.state, __game.pos, __game.v*3.6]")), flush=True)
    shotYs = [-170, -150, -130, -110, -104, -100, -90, -70, -50, -35, -22]
    await t.ev(f"window.__SHOTAT={json.dumps(shotYs)}")
    plan = plans[tag]
    for i in range(len(shotYs) + 2):
        r = await t.ev(DRIVE, [plan, 32, -16 if tag != 'left' else -15, 60 * 60, 30])
        print('SEG', i, J(r), flush=True)
        if r['state'] in ('question', 'choose'): break
        await t.shot(f'D_{tag}_pov_Y{int(r["Y"])}', 300)
        if int(r['Y']) in (-104, -50, -35, -22) or (-106 < r['Y'] < -100):
            await t.ev(TOP, 38); await t.shot(f'D_{tag}_top_Y{int(r["Y"])}', 300); await t.ev(CLIPOFF)
    await t.ev("(()=>{const g=__game; for(let i=0;i<600 && g.state!=='choose';i++) window.__upd(1/60); return g.state;})()")
    await t.shot(f'D_{tag}_choose', 400)
    NL = await t.ev("window.__NL")
    json.dump(NL, open(f'logs_r7/npc_{tag}.json', 'w'))
    print('NLEN', len(NL), 'END', J(await t.ev("[__game.state, __game.stopPos, __game.hearts, +__game.score.toFixed(1)]")), flush=True)
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == "__main__": run(go)
