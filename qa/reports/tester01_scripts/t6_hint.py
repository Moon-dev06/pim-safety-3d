# รอบ 6: ตำแหน่งคำแนะนำ (hint) เทียบป้ายนำทาง/ชื่อด่าน/ป้ายคำถาม/กระดาน PIM/ข้อความเตือน — 1280x720 (คีย์บอร์ด) และ 844x390 (จอสัมผัส ทั้งโหมดปุ่มและจำลองโหมดเอียง)
#   เล่นเวลาจริง (ไม่ freeze) จาก startY=-30: คำแนะนำ 6 วิ ยังค้างตอนป้ายคำถามขึ้นไหม
from t6lib import *
R = """((ids)=>Object.fromEntries(ids.map(id=>{const e=document.getElementById(id); if(!e) return [id,null]; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
  return [id, {vis: !(e.hidden||cs.display==='none'||cs.visibility==='hidden') && +cs.opacity>0.05, op:+(+cs.opacity).toFixed(2), z: cs.zIndex, x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height), text:(e.innerText||'').trim().slice(0,40)}]})))"""
IDS = ['hint', 'nav', 'levelTitle', 'ask', 'board', 'question', 'warning', 'speedVal', 'limitSign', 'hearts', 'score', 'leanMeter', 'modeBtn', 'btnLeft', 'btnRight', 'btnAccel', 'btnBrake', 'caption', 'toast', 'timer']
def inter(a, b):
    if not a or not b or not a['vis'] or not b['vis']: return 0
    return max(0, min(a['x']+a['w'], b['x']+b['w']) - max(a['x'], b['x'])) * max(0, min(a['y']+a['h'], b['y']+b['h']) - max(a['y'], b['y']))
MIR = r"""(() => { const g = __game; if (!g.vmMirrors || !g.vmCam) return null; const W = innerWidth, H = innerHeight; const out = []; g.vmMirrors.updateMatrixWorld(true); g.vmCam.updateMatrixWorld(true);
  const V = g.player.position.constructor; const parts = g.vmMirrors.children.length ? g.vmMirrors.children : [g.vmMirrors];
  for (const m of parts) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; m.traverse(o => { if (!o.isMesh) return; const pa = o.geometry.attributes.position; const st = Math.max(1, Math.floor(pa.count / 400)); for (let i = 0; i < pa.count; i += st) { const v = new V().fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld).project(g.vmCam); const sx = (v.x * 0.5 + 0.5) * W, sy = (-v.y * 0.5 + 0.5) * H; x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); } });
    if (x0 < 1e8) out.push({vis: g.vmMirrors.visible, x: Math.round(x0), y: Math.round(y0), w: Math.round(x1 - x0), h: Math.round(y1 - y0)}); }
  return out; })()"""
def report(tag, rs, mir=None):
    h = rs['hint']; ov = {k: inter(h, rs[k]) for k in IDS if k != 'hint'}
    print('RECT', tag, J({'hint': h, 'nav': rs['nav'], 'levelTitle': rs['levelTitle'], 'ask': rs['ask'], 'board': rs['board'], 'warning': rs['warning']}), flush=True)
    if mir:
        for i, m in enumerate(mir): ov[f'mirror{i}'] = inter(h, {**m, 'vis': m['vis']})
        print('MIRRORS', tag, J(mir), flush=True)
    print('OVERLAP', tag, J({k: v for k, v in ov.items() if v}), 'hintBelowNav', (h['y'] >= rs['nav']['y'] + rs['nav']['h']) if rs['nav']['vis'] else None, flush=True)
async def one(p, vw, vh, touch, tiltSim):
    sfx = 'B' + f'{vw}' + ('_tilt' if tiltSim else '')
    t = T(p, 'startY=-30', vw, vh)
    if touch: t.ctxopt = {'has_touch': True, 'is_mobile': True, 'device_scale_factor': 1}
    await t.open(); await t.ev("window.__norender=false")
    if tiltSim:
        # จำลองเซนเซอร์เอียง: ส่ง deviceorientation ตลอด ให้เกมเข้าโหมดเอียงจริง
        await t.ev("(()=>{ window.DeviceOrientationEvent && (DeviceOrientationEvent.requestPermission = undefined); setInterval(()=>window.dispatchEvent(Object.assign(new Event('deviceorientation'), {alpha:0, beta:0, gamma:0})), 50); return 1; })()")
    # ยืดเวลาแสดงคำแนะนำ (เฉพาะในหน้าทดสอบ ไม่แก้ไฟล์เกม) ให้ถ่ายภาพทันขณะป้ายนำทางขึ้นพร้อมกัน — เครื่องทดสอบถ่ายภาพช้ากว่า 6 วิ
    await t.ev("(()=>{ const h=__game.hud; const o=h.hint.bind(h); h.hint=(txt, ms)=>o(txt, 600000); return 1; })()")
    await t.ev("document.querySelector('#intro .hit').click()")
    await t.pg.wait_for_function("__game.state==='topic'", timeout=60000)
    rs = await t.ev(R, IDS); report(sfx + '_topic', rs); await t.shot(f'H_{sfx}_topic', 100)
    await t.pg.wait_for_function("__game.state==='drive'", timeout=60000)
    await t.pg.wait_for_timeout(300)
    rs = await t.ev(R, IDS); print('MODE', await t.ev("[__game.touch, __game.input.mode]"), flush=True); report(sfx + '_drive', rs, await t.ev(MIR)); await t.shot(f'H_{sfx}_drive', 100)
    # ขับต่อเวลาจริง: เร่งแล้วเบรก จนป้ายคำถาม
    await t.pg.keyboard.down('ArrowUp')
    for _ in range(400):
        s = await t.ev("[__game.state, __game.pos.Y]")
        if s[0] == 'drive' and s[1] > -16: await t.pg.keyboard.up('ArrowUp'); await t.pg.keyboard.down('ArrowDown')
        if s[0] in ('question',): break
        await t.pg.wait_for_timeout(40)
    await t.pg.keyboard.up('ArrowDown'); await t.pg.keyboard.up('ArrowUp')
    rs = await t.ev(R, IDS); report(sfx + '_question', rs); await t.shot(f'H_{sfx}_question', 100)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
async def go(p):
    await one(p, 1280, 720, False, False)
    await one(p, 844, 390, True, False)
    await one(p, 844, 390, True, True)
run(go)
