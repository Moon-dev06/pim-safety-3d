# tester03 zfight r1 — ตัวช่วย: ตรวจ "ความลึกเท่ากันพอดี" (depth tie) ด้วยการเรนเดอร์ 2 รอบ LessEqual vs Less
# พิกเซลที่ต่างกัน = มีผิว 2 ชั้นที่ค่าความลึกในบัฟเฟอร์เท่ากัน -> ผู้ชนะขึ้นกับลำดับวาด = Z-fighting (กะพริบเมื่อกล้องขยับ)
import sys, json, base64, io
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester03_scripts')
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester03_scripts/r6')
from t03lib6 import *
TIE = r"""(() => { const g = __game; const T = window.__THREE;
  const allMats = () => { const s = new Set(); for (const sc of [g.scene, g.vmScene]) if (sc) sc.traverse(o => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => s.add(m)); }); return [...s]; };
  window.__setDF = (fn) => { for (const m of allMats()) m.depthFunc = fn; };
  const gl = g.renderer.getContext();
  const read = () => { const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight; const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return [px, W, H]; };
  // view: {mode:'pov', X, Y, h} | {mode:'free', p:[x,y,z], l:[x,y,z], fov, near}
  const setup = (v) => { const c = g.camera;
    if (v.mode === 'pov') { g.camMode = 'pov'; g.setRiderVisible(false); g.pos.X = v.X; g.pos.Y = v.Y; g.heading = v.h || 0; g.phi = 0; g.v = 0; g.t = 1.0; g.syncPlayer(); g.world.follow(g.player.position);
      for (let i = 0; i < 4; i++) g.updateCamera(1); if (v.dx || v.dy || v.dz) { c.position.x += v.dx || 0; c.position.y += v.dy || 0; c.position.z += v.dz || 0; } if (v.rot) { c.rotation.y += v.rot; } c.updateMatrixWorld(true);
      if (c.near !== 0.1) { c.near = 0.1; c.updateProjectionMatrix(); }
      if (v.vmcam) { const k = g.vmCam; k.position.set(...v.vmcam.p); k.up.set(0,1,0); k.lookAt(...v.vmcam.l); k.fov = v.vmcam.fov || 64; k.updateProjectionMatrix(); k.updateMatrixWorld(true); } else if (g.vmView) { g.setVmView(g.vmView); } if (v.phi !== undefined) { g.phi = v.phi; } }
    else { g.camMode = 'free'; if (v.player !== undefined) g.setRiderVisible(!!v.player); if (v.X !== undefined) { g.pos.X = v.X; g.pos.Y = v.Y; g.heading = 0; g.phi = 0; g.syncPlayer(); }
      c.fov = v.fov || 60; c.near = v.near || 0.1; c.position.set(...v.p); c.up.set(0, 1, 0); c.lookAt(...v.l); if (v.rot) c.rotateY(v.rot); c.updateProjectionMatrix(); c.updateMatrixWorld(true); g.world.follow(g.player.position); } };
  window.__tieView = (v, wantImg) => { setup(v); g.mirrorFrame = 0; g.render(); const T0 = performance.now(); if (!gl.drawingBufferWidth || gl.isContextLost()) throw new Error('CTXLOST');
    window.__setDF(T.LessEqualDepth); g.mirrorFrame = 0; g.render(); const [a, W, H] = read(); const img = wantImg ? g.renderer.domElement.toDataURL('image/jpeg', 0.92) : null;
    window.__setDF(T.LessDepth); g.mirrorFrame = 0; g.render(); const [b] = read(); { let nz = 0; for (let i = 0; i < a.length; i += 4000) if (a[i] | a[i+1] | a[i+2]) nz++; if (nz < 20) throw new Error('CTXLOST-black'); }
    window.__setDF(T.LessEqualDepth);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const cx = cv.getContext('2d'); const id = cx.createImageData(W, H); let cnt = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = ((H - 1 - y) * W + x) * 4, o = (y * W + x) * 4;
      const d = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i+1] - b[i+1]), Math.abs(a[i+2] - b[i+2]));
      const m = d > 6 ? 255 : 0; if (m) cnt++; id.data[o] = m; id.data[o+1] = d > 6 ? Math.min(255, d * 4) : 0; id.data[o+2] = 0; id.data[o+3] = 255; }
    cx.putImageData(id, 0, 0);
    return { cnt, W, H, ms: Math.round(performance.now() - T0), img, mask: cnt ? cv.toDataURL('image/png') : null, cam: [c2(g.camera.position), g.camera.fov, g.camera.near] }; };
  const c2 = (p) => [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)];
  // รูปภาพธรรมดา (สำหรับคู่ภาพก่อน/หลังขยับ)
  window.__plain = (v) => { setup(v); window.__setDF(T.LessEqualDepth); g.mirrorFrame = 0; g.render(); return g.renderer.domElement.toDataURL('image/png'); };
  // ยิงรังสีผ่านพิกเซล (u,v 0..1) -> ผิว 2 ชั้นแรก
  window.__pick = (v, pts) => { setup(v); const cam = g.camera; const rc = new T.Raycaster(); const out = [];
    for (const [u, w] of pts) { rc.setFromCamera(new T.Vector2(u * 2 - 1, -(w * 2 - 1)), cam);
      const hs = rc.intersectObjects(g.scene.children, true).filter(h => { let n = h.object; while (n) { if (!n.visible) return false; n = n.parent; } return h.object.isMesh && !(h.object.material && h.object.material.isMeshBasicMaterial && h.object.material.side === T.BackSide); });
      const H = hs.slice(0, 4).map(h => { const m = Array.isArray(h.object.material) ? h.object.material[h.face ? h.face.materialIndex : 0] : h.object.material; const chain = []; let n = h.object; while (n && chain.length < 5) { chain.push(n.name || n.type); n = n.parent; }
        const nw = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : null;
        return { d: +h.distance.toFixed(4), p: c2(h.point), mesh: chain.join('<'), mat: m ? (m.name || m.type) : '', fi: h.faceIndex, n: nw ? c2(nw) : null, ro: h.object.renderOrder, tr: m ? m.transparent : false, dw: m ? m.depthWrite : true }; });
      out.push({ u, v: w, hits: H }); }
    return out; };
  return 1; })()"""

def save_url(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(base64.b64decode(url.split(',', 1)[1])); return path

async def opengame(p, vw=1280, vh=720, startY=-172):
    t = T(p, query=f'startY={startY}', vw=vw, vh=vh)
    await t.open(start=True)
    await t.ev(NOLOOP); await t.ev(TIE); await t.hud(False)
    return t
