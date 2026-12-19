# tester01 รอบ 1 — ตัวช่วยเพิ่มเติม: หยุดลูปเวลาจริง (freeze) แล้วก้าวเวลาเอง + วัดการชน/ลอยของรถในเหตุการณ์
from t01lib import *

FREEZE = """(() => { const g = __game; if (!window.__upd) { window.__upd = g.update.bind(g);
  g.update = function (dt) { if (window.__freeze) return; window.__upd(dt); }; } window.__freeze = true; return true; })()"""

# ก้าวเวลา n เฟรมด้วย update จริง (ขณะ freeze ลูปจริงไม่เดินเวลา แต่ยังเรนเดอร์)
STEP = """(([n, ctlSrc, stopStates]) => { const g = __game; const ctl = ctlSrc ? eval(ctlSrc) : null; let k = 0;
  for (; k < n; k++) { if (ctl && ctl(g, k) === false) break; window.__upd(1/60); if (stopStates && stopStates.includes(g.state)) break; }
  g.updateCamera(1/60);
  return {k, state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), v: +(g.v*3.6).toFixed(1), phi: +(g.phi*57.3).toFixed(1), score: +g.score.toFixed(1), hearts: g.hearts}; })"""

# วัดกล่องจริงของ mesh (ไม่รวมเงา blob) ในกรอบพิกัดของอีกคัน -> ระยะห่าง/ความลึกที่ซ้อนกัน (m), จุดต่ำสุด (m)
GEOM = r"""(() => {
  const g = __game; const V = g.player.position.constructor; const M = g.player.matrixWorld.constructor;
  window.__pts = (obj) => { obj.updateMatrixWorld(true); const pts = []; obj.traverse(o => { if (!o.isMesh || o.name === 'blob' || !o.visible) return;
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox;
      for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) pts.push(new V(x, y, z).applyMatrix4(o.matrixWorld)); });
    return pts; };
  window.__box = (pts, inv) => { let a = [1e9,1e9,1e9], b = [-1e9,-1e9,-1e9]; for (const p0 of pts) { const p = inv ? p0.clone().applyMatrix4(inv) : p0;
      const c = [p.x, p.y, p.z]; for (let i = 0; i < 3; i++) { a[i] = Math.min(a[i], c[i]); b[i] = Math.max(b[i], c[i]); } } return {a, b}; };
  // ระยะห่างบนพื้น (x,z) ระหว่าง A กับ B ในกรอบของ B (บวก = ห่าง, ลบ = ซ้อนกันลึกเท่านั้น)
  window.__gap = (A, B) => { const inv = new M().copy(B.matrixWorld).invert(); const pa = window.__pts(A), pb = window.__pts(B);
    const ba = window.__box(pa, inv), bb = window.__box(pb, inv);
    const gx = Math.max(bb.a[0] - ba.b[0], ba.a[0] - bb.b[0]), gz = Math.max(bb.a[2] - ba.b[2], ba.a[2] - bb.b[2]);
    return (gx > 0 || gz > 0) ? Math.hypot(Math.max(0, gx), Math.max(0, gz)) : Math.max(gx, gz); };
  window.__gap2 = (A, B) => { const x = window.__gap(A, B), y = window.__gap(B, A); return Math.max(x, y); }; // ใช้กรอบที่ให้ผลแม่นกว่า
  window.__minY = (A) => { const p = window.__pts(A); let m = 1e9; for (const q of p) m = Math.min(m, q.y); return m; };
  return true; })()"""


async def to_choose(t, stopAt=-12):
    await t.start()
    await t.ev(FREEZE)
    r = await t.ev(STEP, [60 * 30, f"(g)=>{{ g.input.btn.brake = g.pos.Y>{stopAt}?1:0; }}", ['question']])
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    return r
